"""Panda3D tabanlı, isteğe bağlı Basit3D görüntüleyicisi."""


def sahneyi_goster(sahne):
    try:
        from direct.showbase.ShowBase import ShowBase
        from direct.interval.LerpInterval import LerpHprInterval, LerpPosInterval, LerpScaleInterval
        from panda3d.core import (
            AmbientLight, DirectionalLight, Vec3, Vec4, WindowProperties, loadPrcFileData,
        )
    except ImportError as e:
        raise ImportError("Panda3D gerekli") from e

    loadPrcFileData("", f"win-size {sahne['genislik']} {sahne['yukseklik']}")

    class Basit3DPencere(ShowBase):
        def __init__(self):
            ShowBase.__init__(self)
            if self.win:
                ozellikler = WindowProperties()
                ozellikler.setTitle(sahne["baslik"])
                self.win.requestProperties(ozellikler)
            self.setBackgroundColor(_renk(sahne["arka_plan"]))
            self.disableMouse()
            if self.camera:
                self.camera.setPos(9, -14, 9)
                self.camera.lookAt(0, 0, 0)

            ortam = AmbientLight("basit3d-ortam")
            ortam.setColor(Vec4(0.58, 0.58, 0.62, 1))
            yon = DirectionalLight("basit3d-isik")
            yon.setColor(Vec4(0.9, 0.9, 0.85, 1))
            yon.setDirection(Vec3(-1, 1, -2))
            self.render.setLight(self.render.attachNewNode(ortam))
            self.render.setLight(self.render.attachNewNode(yon))

            dugumler = {}
            for oge in sahne["varliklar"].values():
                model = self.loader.loadModel(
                    "models/misc/sphere" if oge["tur"] == "kure" else "models/box"
                )
                if model is None or model.isEmpty():
                    raise RuntimeError("Panda3D yerleşik şekil modeli yüklenemedi")
                model.reparentTo(self.render)
                model.setName(oge["ad"])
                model.setPos(*oge["konum"])
                x, y, z = oge["donus"]
                model.setHpr(z, x, y)
                model.setScale(*oge["olcek"])
                model.setColor(_renk(oge["renk"]))
                dugumler[oge["ad"]] = model

            for anim in sahne["animasyonlar"]:
                dugum = dugumler[anim["ad"]]
                sure, hedef = anim["saniye"], anim["hedef"]
                if anim["ozellik"] == "konum":
                    hareket = LerpPosInterval(dugum, sure, Vec3(*hedef))
                elif anim["ozellik"] == "donus":
                    hareket = LerpHprInterval(dugum, sure, Vec3(hedef[2], hedef[0], hedef[1]))
                else:
                    hareket = LerpScaleInterval(dugum, sure, Vec3(*hedef))
                hareket.start()

    Basit3DPencere().run()


def _renk(kod):
    """#RRGGBB rengini Panda3D'nin 0..1 RGBA biçimine çevirir."""
    return tuple(int(kod[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1,)
