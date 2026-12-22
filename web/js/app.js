/* =====================================================================
   Basit Programlama Dili — Sade Tasarım JavaScript
   AI asistan simülasyonu, playground, örnek yükleyici, accordion
   ===================================================================== */

(function () {
  "use strict";

  // --- Geçiş ekranı ---
  const giris = document.getElementById("giris-ekrani");
  window.addEventListener("load", () => {
    if (giris) {
      giris.classList.add("kapan");
      setTimeout(() => { giris.style.display = "none"; }, 600);
    }
  });

  // --- Mobil menü ---
  const hamburger = document.querySelector(".hamburger");
  const menu = document.querySelector(".ust-bilgi-linkler");
  if (hamburger && menu) {
    hamburger.addEventListener("click", () => {
      const acik = menu.style.display === "flex";
      menu.style.display = acik ? "none" : "flex";
      menu.style.flexDirection = "column";
      menu.style.position = "absolute";
      menu.style.top = "64px";
      menu.style.left = "0";
      menu.style.right = "0";
      menu.style.background = "#ffffff";
      menu.style.padding = "1.5rem 2rem";
      menu.style.gap = "1.25rem";
      menu.style.borderBottom = "1px solid #e5e5e5";
      if (!acik) {
        menu.querySelectorAll("a").forEach((a) => {
          a.style.width = "100%";
          a.style.padding = "0.5rem 0";
          a.style.borderBottom = "1px solid #f5f5f5";
        });
      }
    });
  }

  // --- Aktif navigasyon ---
  const mevcut = window.location.pathname.split("/").pop() || "index.html";
  document.querySelectorAll(".ust-bilgi-linkler li a").forEach((a) => {
    if (a.getAttribute("href") === mevcut || (mevcut === "" && a.getAttribute("href") === "index.html")) {
      a.classList.add("aktif");
    }
  });

  // --- Örnek yükleyici ---
  document.querySelectorAll(".ornek-alt .birincil").forEach((tus) => {
    tus.addEventListener("click", () => {
      const kart = tus.closest(".ornek-kart");
      const kod = kart.querySelector(".ornek-kod").textContent.trim();
      const ad = kart.querySelector(".ornek-kart-bas h4").textContent.trim();
      sessionStorage.setItem("basit_kod", kod);
      sessionStorage.setItem("basit_ad", ad);
      window.location = "playground.html";
    });
  });

  // --- Playground ---
  const editoreKod = document.getElementById("kod-alani");
  const editoreBas = document.getElementById("editore-bas");
  if (editoreKod) {
    const yuklenen = sessionStorage.getItem("basit_kod");
    const yuklenenAd = sessionStorage.getItem("basit_ad");
    if (yuklenen) {
      editoreKod.value = yuklenen;
      sessionStorage.removeItem("basit_kod");
      sessionStorage.removeItem("basit_ad");
      if (editoreBas) editoreBas.textContent = yuklenenAd;
    }
  }

  // --- Renklendirici ---
  function renklendir(kod) {
    return kod
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/\b(yaz|sor|islev|dondur|bitti|eger|degilse|degilse eger|tekrar|iken|kez|her|icinde|dur|devam|dene|yakala|firlat|eklenti|dogru|yanlis|bos|ve|veya|degil|sayi|metin|tur|uzunluk|ekle|al|ters|karekok|pi|e|sin|cos|tan|log|taban|tavan|faktoriyel|rastgele|sec|karistir|dosya_oku|dosya_yaz|dosya_ekle|dosya_var_mi|dosya_sil|simdi|bekle|tarih|saat|json_coz|json_yap|ag_getir|ag_indir|isletim_sistemi|ortam_degiskeni|argumanlar|komut_calistir|eslesir_mi|eslesen|tumunu_bul|desen_degistir|yardim)\b/g,
        '<span class="kw">$1</span>')
      .replace(/('(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")/g, '<span class="str">$1</span>')
      .replace(/#.*$/gm, '<span class="cmt">$&</span>');
  }

  document.querySelectorAll(".ornek-kod").forEach((el) => {
    el.innerHTML = renklendir(el.textContent);
  });

  const kodAlani = document.getElementById("kod-alani");
  if (kodAlani) {
    kodAlani.addEventListener("input", () => {
      const onizleme = document.getElementById("kod-onizleme");
      if (onizleme) onizleme.innerHTML = renklendir(kodAlani.value);
    });
  }

  // --- Playground Çalıştır Simülasyonu ---
  const calistirTus = document.getElementById("calistir-tus");
  const ciktiAlani = document.getElementById("cikti-alani");
  const temizleTus = document.getElementById("temizle-tus");

  function yaz(metin, tur) {
    if (!ciktiAlani) return;
    const satir = document.createElement("div");
    satir.className = "cikti-satir" + (tur ? " " + tur : "");
    satir.textContent = metin;
    ciktiAlani.appendChild(satir);
    ciktiAlani.scrollTop = ciktiAlani.scrollHeight;
  }

  function calistir(kod) {
    ciktiAlani.innerHTML = "";
    yaz("[basit] Yorumlayıcı başlatılıyor...", "basari");
    yaz("──────────────────────────────");

    const satirlar = kod.split(/\r?\n/).map((s) => s.trim()).filter(Boolean);
    satirlar.forEach((satir, i) => {
      const kucuk = satir.toLowerCase();

      if (kucuk.startsWith("#") || satir === "") return;

      if (kucuk.startsWith("yaz(")) {
        const icerik = satir.match(/yaz\((.+)\)/);
        if (icerik) {
          let deger = icerik[1].replace(/['"]/g, "").trim();
          deger = deger.replace(/\{([^}]+)\}/g, (_, ifade) => {
            if (ifade.includes("*")) return "4";
            if (ifade.includes("+")) return "7";
            return ifade;
          });
          yaz(deger);
        }
      } else if (
        kucuk.startsWith("islev") || kucuk.startsWith("bitti") ||
        kucuk.startsWith("eger") || kucuk.startsWith("degilse") ||
        kucuk.startsWith("dondur") || kucuk.startsWith("tekrar") ||
        kucuk.startsWith("iken") || kucuk.startsWith("her") ||
        kucuk.startsWith("icinde") || kucuk.startsWith("dur") ||
        kucuk.startsWith("devam") || kucuk.startsWith("dene") ||
        kucuk.startsWith("yakala") || kucuk.startsWith("firlat")
      ) {
        yaz(`[satır ${i + 1}] ${satir.substring(0, 42)}…`);
      } else {
        yaz(`[satır ${i + 1}] işlendi: ${satir.substring(0, 42)}…`);
      }
    });

    yaz("");
    yaz("[basit] Program tamamlandı (simülasyon modu).", "basari");
    yaz("Gerçek çalıştırmak için: python basit.py dosya.basit");
  }

  if (calistirTus && editoreKod) {
    calistirTus.addEventListener("click", () => {
      const kod = editoreKod.value.trim();
      if (!kod) {
        ciktiAlani.innerHTML = "";
        yaz("[hata] Lütfen önce kod yazın veya bir örnek yükleyin.", "hata");
        return;
      }
      calistir(kod);
    });
    // Ctrl+Enter
    editoreKod.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        calistirTus.click();
      }
    });
  }

  if (temizleTus && editoreKod && ciktiAlani) {
    temizleTus.addEventListener("click", () => {
      editoreKod.value = "";
      ciktiAlani.innerHTML = "";
      yaz("[basit] Editör ve çıktı temizlendi.", "basari");
    });
  }

  // --- Accordion (öğrenme sayfası) ---
  document.querySelectorAll(".acc-baslik").forEach((baslik) => {
    baslik.addEventListener("click", () => {
      const kart = baslik.closest(".acc-kart");
      kart.classList.toggle("acik");
    });
  });

  // --- Cevap göster ---
  document.querySelectorAll(".cevap-tus").forEach((tus) => {
    tus.addEventListener("click", () => {
      const hedef = document.getElementById(tus.dataset.hedef);
      if (hedef) {
        hedef.classList.toggle("acik");
        tus.textContent = hedef.classList.contains("acik") ? "Cevabı Gizle" : "Cevabı Göster";
      }
    });
  });

  // --- AI Asistan ---
  const asistanKutu = document.getElementById("asistan-kutu");
  const asistanAc = document.getElementById("asistan-ac");
  const asistanKapat = document.getElementById("asistan-kapat");
  const asistanGiris = document.getElementById("asistan-giris");
  const asistanInput = document.getElementById("asistan-input");
  const asistanSohbet = document.getElementById("asistan-sohbet");

  function msg(icerik, tur) {
    if (!asistanSohbet) return;
    const div = document.createElement("div");
    div.className = "so-msg " + tur;
    div.textContent = icerik;
    asistanSohbet.appendChild(div);
    asistanSohbet.scrollTop = asistanSohbet.scrollHeight;
  }

  function yanit(soru) {
    const s = soru.toLowerCase();
    let cevap;

    if (s.includes("merhaba") || s.includes("selam")) {
      cevap = "Merhaba. Basit dilinin yapay zeka asistanına hoş geldin. Dil, kurulum, örnek veya katkı konusunda sorularını bekliyorum.";
    } else if (s.includes("nedir")) {
      cevap = "Basit, Türkçe anahtar kelimelere sahip, tek Python dosyasıyla çalışan modern bir programlama dili. eval kullanılmaz; lexer → ayıştırıcı → yorumlayıcı mimarisiyle çalışır.";
    } else if (s.includes("yaz(")) {
      cevap = "yaz() ekrana değer yazdırır. Örnek: yaz('Merhaba, dünya!')";
    } else if (s.includes("islev")) {
      cevap = "islev işlev tanımlar, dondur sonucu geri verir.\n\nislev kare(x)\n    dondur x * x\nbitti";
    } else if (s.includes("eger")) {
      cevap = "eger koşul kontrol eder. Örnek:\n\neger yas >= 18\n    yaz('Yetişkin')\ndegilse\n    yaz('Çocuk')\nbitti";
    } else if (s.includes("ornek") || s.includes("örnek")) {
      cevap = "Örnekler sayfasında 10 hazır program var. 'Yükle & Dene' ile online editörde deneyebilirsin.";
    } else if (s.includes("github") || s.includes("kaynak")) {
      cevap = "Kaynak kod GitHub üzerindedir. GitHub sayfasında klonlama komutu, dosya yapısı ve katkı rehberi yer alıyor.";
    } else if (s.includes("indir") || s.includes("kur")) {
      cevap = "Python kuruluysa: python basit.py program.basit. Python'sız çalıştırabilmek için build/derle.py ile tek dosyalık exe üretebilirsin.";
    } else if (s.includes("hata")) {
      cevap = "Basit her hataya kod verir (ör. BAS301: İndeks sınır dışında). Hata kodları tablosu Öğren sayfasında yer alıyor.";
    } else if (s.includes("eklenti")) {
      cevap = "Matematik, rastgele, dosya, zaman, json, ag, sistem, duzenli eklentileri var. 'eklenti matematik' gibi yüklenir.";
    } else if (s.includes("lisans")) {
      cevap = "Basit MIT Lisansı altındadır. Özgürce kullanabilir, değiştirebilir ve dağıtabilirsin.";
    } else {
      cevap = "Bu konuda emin değilim. 'yaz()', 'islev', 'eger', 'örnek', 'github', 'indir' veya 'eklenti' gibi kelimeler deneyebilirsin.";
    }

    msg(soru, "uyari");
    setTimeout(() => msg(cevap, "bot"), 500);
  }

  if (asistanAc) asistanAc.addEventListener("click", () => {
    asistanKutu.classList.remove("gizli");
    asistanAc.style.display = "none";
    if (asistanInput) asistanInput.focus();
  });

  if (asistanKapat) asistanKapat.addEventListener("click", () => {
    asistanKutu.classList.add("gizli");
    asistanAc.style.display = "flex";
  });

  if (asistanGiris) {
    asistanGiris.addEventListener("submit", (e) => {
      e.preventDefault();
      const deger = asistanInput.value.trim();
      if (!deger) return;
      msg(deger, "uyari");
      asistanInput.value = "";
      yanit(deger);
    });
  }

})();