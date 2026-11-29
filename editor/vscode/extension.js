// Basit dili için VS Code uzantısı.
// - Hataları kırmızıyla işaretler (basit --lint).
// - Ctrl+F5 ile programı çalıştırır.
// Çalıştırılabilir dosya şu sırayla aranır:
//   1) basit.calistiriciYolu ayarı
//   2) eklentinin içindeki bin/ klasörü (Python gerekmez)
//   3) .basit dosyasının yakınındaki basit.py (Python gerekir)
const vscode = require("vscode");
const path = require("path");
const fs = require("fs");
const { execFile } = require("child_process");

const koleksiyon = vscode.languages.createDiagnosticCollection("basit");
const zamanlayicilar = new Map();
let eklentiKlasoru = null;
let uyariVerildi = false;

function platformDosyasi() {
  if (process.platform === "win32") return "basit-win.exe";
  if (process.platform === "darwin") return "basit-macos";
  return "basit-linux";
}

function basitPyBul(belge) {
  let klasor = path.dirname(belge.uri.fsPath);
  for (let i = 0; i < 4; i++) {
    const aday = path.join(klasor, "basit.py");
    if (fs.existsSync(aday)) return aday;
    const ust = path.dirname(klasor);
    if (ust === klasor) break;
    klasor = ust;
  }
  return null;
}

// Hangi programla çalışılacağını döndürür: { komut, onEk } ya da null.
function calistiriciBul(belge) {
  const ayar = vscode.workspace.getConfiguration("basit");

  const elle = ayar.get("calistiriciYolu");
  if (elle && fs.existsSync(elle)) return { komut: elle, onEk: [] };

  if (eklentiKlasoru) {
    const paket = path.join(eklentiKlasoru, "bin", platformDosyasi());
    if (fs.existsSync(paket)) {
      if (process.platform !== "win32") {
        try { fs.chmodSync(paket, 0o755); } catch { /* salt okunur olabilir */ }
      }
      return { komut: paket, onEk: [] };
    }
  }

  const basitPy = basitPyBul(belge);
  if (basitPy) {
    return { komut: ayar.get("python") || "python", onEk: [basitPy] };
  }
  return null;
}

function tirnakla(metin) {
  return `"${metin}"`;
}

// Terminale yazılacak komut. Windows PowerShell tırnaklı yolu & ile çalıştırır.
function terminalKomutu(cal, dosya) {
  const parcalar = [cal.komut, ...cal.onEk, dosya].map(tirnakla).join(" ");
  return process.platform === "win32" ? `& ${parcalar}` : parcalar;
}

function denetle(belge) {
  if (belge.languageId !== "basit") return;

  const cal = calistiriciBul(belge);
  if (!cal) {
    koleksiyon.set(belge.uri, []);
    return;
  }

  const surec = execFile(
    cal.komut,
    [...cal.onEk, "--lint", "-"],
    { timeout: 5000, encoding: "utf8" },
    (hata, cikti) => {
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

async function programiCalistir() {
  const editor = vscode.window.activeTextEditor;
  if (!editor || editor.document.languageId !== "basit") {
    vscode.window.showWarningMessage("Basit: Çalıştırmak için bir .basit dosyası aç.");
    return;
  }
  const belge = editor.document;
  if (belge.isUntitled) {
    vscode.window.showWarningMessage("Basit: Önce dosyayı kaydet.");
    return;
  }
  await belge.save();

  const cal = calistiriciBul(belge);
  if (!cal) {
    vscode.window.showErrorMessage(
      "Basit: Çalıştırılabilir dosya bulunamadı. Eklentinin bin/ klasörüne basit dosyasını koy ya da basit.py'yi proje içine yerleştir."
    );
    return;
  }

  const klasor = path.dirname(belge.uri.fsPath);
  let terminal = vscode.window.terminals.find((t) => t.name === "Basit");
  if (!terminal) {
    terminal = vscode.window.createTerminal({ name: "Basit", cwd: klasor });
  }
  terminal.show(true);
  // Programın dosya işlemleri (dosya_oku vb.) göreli yollarda dosyanın klasörüne göre çalışsın
  terminal.sendText(`cd ${tirnakla(klasor)}`, true);
  terminal.sendText(terminalKomutu(cal, belge.uri.fsPath), true);
}

function activate(context) {
  eklentiKlasoru = context.extensionPath;
  context.subscriptions.push(koleksiyon);

  context.subscriptions.push(
    vscode.commands.registerCommand("basit.calistir", programiCalistir)
  );

  for (const belge of vscode.workspace.textDocuments) denetle(belge);

  context.subscriptions.push(
    vscode.workspace.onDidOpenTextDocument(denetle),
    vscode.workspace.onDidChangeTextDocument((e) => gecikmeli(e.document)),
    vscode.workspace.onDidSaveTextDocument(denetle),
    vscode.workspace.onDidCloseTextDocument((belge) => {
      koleksiyon.delete(belge.uri);
      clearTimeout(zamanlayicilar.get(belge.uri.toString()));
    })
  );
}

function deactivate() {}

module.exports = { activate, deactivate };
