// Basit için minimal hata ayıklayıcı (Debug Adapter Protocol).
// Hata ayıklama yapmaz: F5 / Ctrl+F5 / ▶ basıldığında programı VS Code'un
// entegre terminalinde çalıştırır. Bu sayede VS Code "hata ayıklayıcı yok"
// uyarısı vermez ve programı kaydedip tek tuşla çalıştırabilirsin.
//
// Bu dosya vscode modülüne bağlı değildir, böylece tek başına test edilebilir.

const path = require("path");

class Yayici {
  constructor() { this.dinleyiciler = []; }
  dinle(f) {
    this.dinleyiciler.push(f);
    return { dispose: () => { this.dinleyiciler = this.dinleyiciler.filter((x) => x !== f); } };
  }
  yay(olay) { for (const f of this.dinleyiciler) f(olay); }
}

class BasitAdapter {
  // calistiriciBul(yol) -> { komut, onEk } | null   (eklenti sağlar)
  constructor(yapilandirma, calistiriciBul) {
    this.yapilandirma = yapilandirma || {};
    this.calistiriciBul = calistiriciBul;
    this.seq = 1;
    this.gonderici = new Yayici();
    this.onDidSendMessage = (f) => this.gonderici.dinle(f);
    this.terminalIstegi = null;
    this.terminalIstekSeq = null;
  }

  gonder(mesaj) {
    mesaj.seq = this.seq++;
    this.gonderici.yay(mesaj);
  }

  cevap(istek, basarili, govde, mesaj) {
    const c = { type: "response", request_seq: istek.seq, command: istek.command, success: basarili };
    if (govde !== undefined) c.body = govde;
    if (mesaj) c.message = mesaj;
    this.gonder(c);
  }

  olay(ad, govde) {
    this.gonder({ type: "event", event: ad, body: govde || {} });
  }

  // VS Code bu metodu çağırır
  handleMessage(mesaj) {
    if (mesaj.type === "request") return this.istekIsle(mesaj);
    if (mesaj.type === "response") return this.yanitIsle(mesaj);
  }

  istekIsle(istek) {
    switch (istek.command) {
      case "initialize":
        this.istemciTerminal = !!(istek.arguments && istek.arguments.supportsRunInTerminalRequest);
        this.cevap(istek, true, { supportsConfigurationDoneRequest: true });
        this.olay("initialized");
        return;

      case "launch":
        this.program = (istek.arguments && istek.arguments.program) || this.yapilandirma.program;
        this.cevap(istek, true);
        return;

      case "configurationDone":
        this.cevap(istek, true);
        this.calistir();
        return;

      case "disconnect":
      case "terminate":
        this.cevap(istek, true);
        this.olay("terminated");
        return;

      default:
        // breakpoint, thread vb. istekler bu dilde yok: boş başarı dön
        this.cevap(istek, true, {});
    }
  }

  yanitIsle(yanit) {
    if (this.terminalIstekSeq !== null && yanit.request_seq === this.terminalIstekSeq) {
      this.terminalIstekSeq = null;
      this.olay("terminated");
    }
  }

  calistir() {
    if (!this.program) {
      this.olay("output", { category: "stderr", output: "Basit: çalıştırılacak .basit veya .basit3d dosyası belirtilmedi.\n" });
      this.olay("terminated");
      return;
    }
    const cal = this.calistiriciBul(this.program);
    if (!cal) {
      this.olay("output", {
        category: "stderr",
        output: "Basit: çalıştırılabilir dosya bulunamadı (bin/ klasörü ya da basit.py).\n",
      });
      this.olay("terminated");
      return;
    }
    const args = [cal.komut, ...cal.onEk, this.program];
    if (!this.istemciTerminal) {
      this.olay("output", {
        category: "stderr",
        output: "Basit: VS Code bu sürümde terminalde çalıştırmayı desteklemiyor. Terminalden elle çalıştır: " + args.join(" ") + "\n",
      });
      this.olay("terminated");
      return;
    }
    this.terminalIstekSeq = this.seq; // gönderilecek isteğin seq'i
    this.gonder({
      type: "request",
      command: "runInTerminal",
      arguments: {
        kind: "integrated",
        title: "Basit",
        cwd: path.dirname(this.program),
        args,
      },
    });
  }
}

module.exports = { BasitAdapter };
