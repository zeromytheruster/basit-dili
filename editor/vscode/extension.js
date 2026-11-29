// Basit dili için VS Code uzantısı: hataları kırmızıyla işaretler.
// Hata denetimi, basit.py'nin --lint modunu çağırarak yapılır.
const vscode = require("vscode");
const path = require("path");
const fs = require("fs");
const { execFile } = require("child_process");

const koleksiyon = vscode.languages.createDiagnosticCollection("basit");
const zamanlayicilar = new Map();
let pythonUyarisiVerildi = false;

// .basit dosyasının yanında ya da üst klasörlerde basit.py'yi arar.
function basitPyBul(belge) {
  const ayar = vscode.workspace.getConfiguration("basit").get("basitPy");
  if (ayar && fs.existsSync(ayar)) return ayar;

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

function denetle(belge) {
  if (belge.languageId !== "basit") return;

  const basitPy = basitPyBul(belge);
  if (!basitPy) {
    koleksiyon.set(belge.uri, []);
    return;
  }

  const python = vscode.workspace.getConfiguration("basit").get("python") || "python";
  const surec = execFile(
    python,
    [basitPy, "--lint", "-"],
    { timeout: 5000, encoding: "utf8" },
    (hata, cikti) => {
      if (hata && hata.code === "ENOENT" && !pythonUyarisiVerildi) {
        pythonUyarisiVerildi = true;
        vscode.window.showWarningMessage(
          `Basit: "${python}" komutu bulunamadı. Ayarlardan basit.python değerini düzelt.`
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

// Yazarken her tuşta değil, duraksayınca denetle.
function gecikmeli(belge) {
  const anahtar = belge.uri.toString();
  clearTimeout(zamanlayicilar.get(anahtar));
  zamanlayicilar.set(anahtar, setTimeout(() => denetle(belge), 400));
}

function activate(context) {
  context.subscriptions.push(koleksiyon);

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
