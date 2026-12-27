// Basit dili için VS Code uzantısı.
// - Hataları kırmızıyla işaretler (basit --lint).
// - F5 / Ctrl+F5 / ▶ ile programı entegre terminalde çalıştırır (src/adapter.js).
// Çalıştırılabilir dosya şu sırayla aranır:
//   1) basit.calistiriciYolu ayarı
//   2) .basit3d dosyasının yakınındaki basit3d.py (Python ve Panda3D gerekir)
//   3) eklentinin içindeki bin/ klasörü (Python gerekmez)
//   4) .basit dosyasının yakınındaki basit.py (Python gerekir)
const vscode = require("vscode");
const path = require("path");
const fs = require("fs");
const { execFile } = require("child_process");
const { BasitAdapter } = require("./src/adapter");
const { ANAHTARLAR, ISLEVLER } = require("./src/dil_bilgisi");

const koleksiyon = vscode.languages.createDiagnosticCollection("basit");
const zamanlayicilar = new Map();
const denetimSurumleri = new Map();
let eklentiKlasoru = null;
let uyariVerildi = false;

function platformDosyasi() {
  if (process.platform === "win32") return "basit-win.exe";
  if (process.platform === "darwin") return "basit-macos";
  return "basit-linux";
}

function basitPyBul(dosyaYolu) {
  let klasor = path.dirname(dosyaYolu);
  for (let i = 0; i < 4; i++) {
    const aday = path.join(klasor, "basit.py");
    if (fs.existsSync(aday)) return aday;
    const ust = path.dirname(klasor);
    if (ust === klasor) break;
    klasor = ust;
  }
  return null;
}

function basit3dPyBul(dosyaYolu) {
  let klasor = path.dirname(dosyaYolu);
  for (let i = 0; i < 5; i++) {
    const aday = path.join(klasor, "basit3d.py");
    if (fs.existsSync(aday)) return aday;
    const ust = path.dirname(klasor);
    if (ust === klasor) break;
    klasor = ust;
  }
  return null;
}

// Hangi programla çalışılacağını döndürür: { komut, onEk } ya da null.
function calistiriciBul(dosyaYolu) {
  const ayar = vscode.workspace.getConfiguration("basit");

  const elle = ayar.get("calistiriciYolu");
  if (elle && fs.existsSync(elle)) return { komut: elle, onEk: [] };

  if (dosyaYolu.toLowerCase().endsWith(".basit3d")) {
    const basit3dPy = basit3dPyBul(dosyaYolu);
    if (basit3dPy) {
      return { komut: ayar.get("python") || "python", onEk: [basit3dPy] };
    }
  }

  if (eklentiKlasoru) {
    const paket = path.join(eklentiKlasoru, "bin", platformDosyasi());
    if (fs.existsSync(paket)) {
      if (process.platform !== "win32") {
        try { fs.chmodSync(paket, 0o755); } catch { /* salt okunur olabilir */ }
      }
      return { komut: paket, onEk: [] };
    }
  }

  const basitPy = basitPyBul(dosyaYolu);
  if (basitPy) {
    return { komut: ayar.get("python") || "python", onEk: [basitPy] };
  }

  // Son çare: sistem PATH'inde kurulu 'basit' komutu (ör. Inno Setup kurulumu)
  const pathEnv = (process.env.PATH || "").split(path.delimiter);
  const exeAdi = process.platform === "win32" ? "basit.exe" : "basit";
  for (const dir of pathEnv) {
    if (!dir) continue;
    const aday = path.join(dir, exeAdi);
    if (fs.existsSync(aday)) return { komut: aday, onEk: [] };
  }
  return null;
}

function denetle(belge) {
  if (belge.languageId !== "basit") return;
  const anahtar = belge.uri.toString();
  const surum = belge.version;
  denetimSurumleri.set(anahtar, surum);

  const cal = calistiriciBul(belge.uri.fsPath);
  if (!cal) {
    koleksiyon.set(belge.uri, []);
    return;
  }

  const surec = execFile(
    cal.komut,
    [...cal.onEk, "--lint", "-"],
    { timeout: 5000, encoding: "utf8" },
    (hata, cikti) => {
      if (belge.isClosed || belge.version !== surum || denetimSurumleri.get(anahtar) !== surum) return;
      if (hata && hata.code === "ENOENT" && !uyariVerildi) {
        uyariVerildi = true;
        vscode.window.showWarningMessage(
          `Basit: "${cal.komut}" bulunamadı. Ayarlardan basit.calistiriciYolu veya basit.python değerini düzelt.`
        );
        return;
      }
      const tanilar = [];
      for (const satir of (cikti || "").split("\n")) {
        if (!satir.trim()) continue;
        let bilgi;
        try {
          bilgi = JSON.parse(satir);
        } catch {
          continue;
        }
        const numara = Math.min(Math.max((bilgi.satir || 1) - 1, 0), belge.lineCount - 1);
        const metin = belge.lineAt(numara).text;
        const bas = metin.search(/\S/);
        const aralik = new vscode.Range(numara, Math.max(bas, 0), numara, metin.length);
        const tani = new vscode.Diagnostic(aralik, bilgi.mesaj, vscode.DiagnosticSeverity.Error);
        tani.code = bilgi.kod;
        tani.source = "Basit";
        tanilar.push(tani);
      }
      koleksiyon.set(belge.uri, tanilar);
    }
  );
  surec.stdin.end(belge.getText());
}

function gecikmeli(belge) {
  const anahtar = belge.uri.toString();
  clearTimeout(zamanlayicilar.get(anahtar));
  zamanlayicilar.set(anahtar, setTimeout(() => denetle(belge), 400));
}

function activate(context) {
  eklentiKlasoru = context.extensionPath;
  context.subscriptions.push(koleksiyon);

  // F5, Ctrl+F5 ve ▶ düğmesi bu hata ayıklayıcıyı kullanır.
  // Böylece "Basit için hata ayıklayıcı yok" uyarısı çıkmaz.
  context.subscriptions.push(
    vscode.debug.registerDebugAdapterDescriptorFactory("basit", {
      createDebugAdapterDescriptor(oturum) {
        return new vscode.DebugAdapterInlineImplementation(
          new BasitAdapter(oturum.configuration, calistiriciBul)
        );
      },
    })
  );

  context.subscriptions.push(
    vscode.languages.registerCompletionItemProvider("basit", {
      provideCompletionItems() {
        const ogeler = [];
        for (const [ad, aciklama] of Object.entries(ANAHTARLAR)) {
          const oge = new vscode.CompletionItem(ad, vscode.CompletionItemKind.Keyword);
          oge.documentation = new vscode.MarkdownString(aciklama);
          ogeler.push(oge);
        }
        for (const [ad, [imza, aciklama]] of Object.entries(ISLEVLER)) {
          const tur = (ad === "pi" || ad === "e")
            ? vscode.CompletionItemKind.Constant
            : vscode.CompletionItemKind.Function;
          const oge = new vscode.CompletionItem(ad, tur);
          oge.detail = imza;
          oge.documentation = new vscode.MarkdownString(aciklama);
          ogeler.push(oge);
        }
        return ogeler;
      },
    }),
    vscode.languages.registerHoverProvider("basit", {
      provideHover(belge, konum) {
        const aralik = belge.getWordRangeAtPosition(konum, /[A-Za-z_çğıöşüÇĞİÖŞÜ0-9]+/);
        if (!aralik) return null;
        const kelime = belge.getText(aralik);
        if (Object.prototype.hasOwnProperty.call(ANAHTARLAR, kelime)) {
          const md = new vscode.MarkdownString(`**${kelime}** *(anahtar kelime)*\n\n${ANAHTARLAR[kelime]}`);
          return new vscode.Hover(md, aralik);
        }
        if (Object.prototype.hasOwnProperty.call(ISLEVLER, kelime)) {
          const [imza, aciklama] = ISLEVLER[kelime];
          const md = new vscode.MarkdownString(`\`${imza}\`\n\n${aciklama}`);
          return new vscode.Hover(md, aralik);
        }
        return null;
      },
    })
  );

  for (const belge of vscode.workspace.textDocuments) denetle(belge);

  context.subscriptions.push(
    vscode.workspace.onDidOpenTextDocument(denetle),
    vscode.workspace.onDidChangeTextDocument((e) => gecikmeli(e.document)),
    vscode.workspace.onDidSaveTextDocument(denetle),
    vscode.workspace.onDidCloseTextDocument((belge) => {
      denetimSurumleri.delete(belge.uri.toString());
      koleksiyon.delete(belge.uri);
      clearTimeout(zamanlayicilar.get(belge.uri.toString()));
    })
  );
}

function deactivate() {}

module.exports = { activate, deactivate };
