"""Build five A4 table sheets. Combat profiles are drawn from the playable text."""
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parents[1] / "mj-dualscreen/scenarios/safari-humain-fiches.pdf"
BOOK = (ROOT / "seance-mj.md").read_text(encoding="utf-8")
W, H = A4
L, R = 47, W - 47
INK, MUTED, ACCENT = "#202d33", "#43565c", "#803e38"


def register_fonts():
    families = [
        (Path("C:/Windows/Fonts"), "segoeui.ttf", "segoeuib.ttf"),
        (Path("/usr/share/fonts/truetype/dejavu"), "DejaVuSans.ttf", "DejaVuSans-Bold.ttf"),
    ]
    for folder, regular, bold in families:
        if (folder / regular).exists():
            pdfmetrics.registerFont(TTFont("Hub", str(folder / regular)))
            pdfmetrics.registerFont(TTFont("HubBold", str(folder / bold)))
            pdfmetrics.registerFontFamily("Hub", normal="Hub", bold="HubBold")
            return
    raise RuntimeError("Installer Segoe UI ou DejaVu Sans.")


def rich(text):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(text))


def color(hexcode):
    return colors.HexColor(hexcode)


class Sheets:
    def __init__(self):
        self.c = Canvas(str(OUT), pagesize=A4, invariant=True, pageCompression=True)
        self.c.setTitle("Safari humain • Fiches de table")
        self.page = 0

    def text(self, x, y, value, size=11, bold=False, ink=INK):
        self.c.setFont("HubBold" if bold else "Hub", size)
        self.c.setFillColor(color(ink))
        self.c.drawString(x, y, value)

    def rule(self, y):
        self.c.setStrokeColor(color("#b7c0bd"))
        self.c.setLineWidth(.6)
        self.c.line(L, y, R, y)

    def para(self, text, size=11.2, leading=15.3, gap=7, ink=INK):
        style = ParagraphStyle("body", fontName="Hub", fontSize=size, leading=leading,
                               alignment=TA_LEFT, textColor=color(ink))
        p = Paragraph(rich(text), style)
        _, h = p.wrap(R-L, H)
        self.y -= h
        p.drawOn(self.c, L, self.y)
        self.y -= gap

    def start(self, title, kicker, description):
        self.page += 1
        self.text(L, H-47, kicker, 10.5, True, ACCENT)
        self.text(L, H-91, title, 30, True)
        self.y = H-111
        self.para(description, ink=MUTED)
        self.rule(self.y-3)
        self.y -= 24

    def section(self, name):
        self.text(L, self.y-14, name, 15, True)
        self.y -= 25

    def notes(self, label):
        self.para(label, size=10, ink=MUTED, gap=4)
        self.rule(self.y-4)
        self.y -= 20

    def finish(self, audience="Meneur de jeu"):
        if self.y < 48:
            raise ValueError(f"Débordement sur la page {self.page} : {self.y}")
        self.rule(40)
        self.text(L, 24, "The Hub  /  Safari humain", 9, ink=MUTED)
        self.c.setFont("Hub", 9)
        self.c.drawRightString(R, 24, f"{audience}     •     {self.page} / 5")
        self.c.showPage()

    def profile(self, name, compact=False):
        match = re.search(r"^### " + re.escape(name) + r" — FP ([^\n]+)\n(.*?)(?=^#{2,3} |\Z)", BOOK, re.M | re.S)
        if not match:
            raise ValueError(name)
        intro, body = match[2].split("\n---\n", 1)
        intro_lines = [line for line in intro.splitlines() if line.startswith("**")]
        self.para(intro_lines[0] + " · **FP** " + match[1], 13, 17, 5)
        self.para(intro_lines[1], 9.9, 14, 3)
        self.para(intro_lines[2], 10.2, 14, 8, MUTED)
        for paragraph in body.strip().split("\n\n"):
            self.para(paragraph, 10.4 if compact else 11.1, 14 if compact else 15, 6)


def build():
    register_fonts()
    s = Sheets()
    s.start("Les trois témoins", "CONDUITE DE SÉANCE", "Quatre PJ de niveau 3. Environ 2 h jusqu’au choix des Verrières, 3 h à 3 h 30 avec le pavillon. Killswitch a donné trois photos pour masquer son intérêt pour Édith.")
    for when, name, role, help_, proof in [
        ("19 h 10  /  Station Cendre", "Abel Sorne", "A signé en connaissance de cause pour payer le loyer de sa sœur. Se cache depuis quatre nuits.", "Une place sans caméra ou rendre la tasse à la marchande.", "Feuillet rouge. Masquer son empreinte et son identité."),
        ("20 h 10  /  Agence des Verrières", "Édith Varenne", "Juriste de Velvet. Son alerte bloquée sur la prise de contrôle a déclenché l’article 17 de son contrat de travail.", "Dire qui envoie la crew et lui laisser choisir où déposer les actes.", "Clause de non-concurrence et avis d’exécution. Elle authentifie les actes et protège ses sources."),
        ("21 h 20  /  Pavillon des essayages", "Nina Bel", "Retoucheuse engagée comme figurante. Revient prendre le manteau où sont ses clés.", "Présenter son ticket 61 à Rami pour lui rendre son manteau et ses clés.", "Badge et récit à visage découvert si elle peut parler aux futurs figurants."),
    ]:
        s.section(name)
        s.para("**" + when + ".** " + role)
        s.para("**Confiance.** " + help_ + "  **Accord.** " + proof)
        s.notes("Santé / destination / pièce confiée à")
    s.section("Si un témoin est exposé")
    s.para("Annoncer le danger avant le jet. Un PJ adjacent peut s’interposer en réaction. Une touche blesse le civil. Une action au contact le stabilise avant la fin du round suivant. Transport à demi-vitesse.")
    s.finish()

    s.start("Le Rappel", "STATION CENDRE   /   19 H 10", "Un seul adversaire actif. Argentique meurt dès l’arrivée des Camtards. Abel gagne la rame pendant que le public se disperse.")
    s.profile("Le Rappel")
    s.section("Pendant le combat")
    s.para("**A** Marché des pièces   ·   **B** Porte avant   ·   **C** Abel entre les sièges   ·   **D** Seconde porte coincée   ·   **E** Passage du Souffle.")
    s.para("Une action ouvre D. Un appel clair aux marchands ouvre E. Si on lui présente les deux billets devant un public, le Rappel dépense sa prochaine action à réclamer son exclusivité.")
    s.para("À 20 PV, il négocie sa sortie. Abel est en sécurité dès que les marchands l’accueillent à E. La navette ou un proche peuvent prendre le relais.")
    s.notes("PV / usages du fusil / cercle annoncé")
    s.finish()

    s.start("Mue", "AGENCE DES VERRIÈRES   /   20 H 10", "Édith parle depuis la cabine D. La queue de Mue prélève les tickets au distributeur B. Au premier appel de son numéro, il dépense son déplacement et son action au guichet désigné.")
    s.profile("Mue")
    s.para("**Extraction.** Une action à D ferme la cloison du personnel. Mue doit dépenser une action pour la rouvrir. Édith peut alors sortir par E ou rejoindre la rue par A pendant qu’il attend au guichet.")
    s.section("À la portière · fin possible")
    s.para("Killswitch réclame la juriste et les deux actes. Nina appelle du vestiaire. « Je peux encore vous attendre ? » Killswitch donne à Yara l’ordre de rentrer avec Édith. Demander aux PJ ce qu’ils répondent à Nina.")
    s.para("S’ils la laissent seule, Irène la tue à 21 h 20. S’ils promettent de venir, couper sur sa réponse et reprendre au pavillon, ou jouer la scène maintenant. Si un relais l’a déjà mise à l’abri, lui faire confirmer sa sortie.")
    s.finish()

    s.start("L’arrestation", "PAVILLON DES ESSAYAGES   /   21 H 20", "Quatre agents de Velvet veulent arrêter les Camtards. Au premier round, deux interpellent la crew, un s’occupe de la file et le dernier accompagne Irène Belgrav. La chasseuse joue à sa propre initiative.")
    s.section("Quatre agents Velvet · FP 1/2 chacun")
    s.profile("Agent de sécurité Velvet", compact=True)
    s.notes("PV par agent     1   ____ / 19       2   ____ / 19       3   ____ / 19       4   ____ / 19")
    s.section("Irène Belgrav")
    s.profile("Irène Belgrav", compact=True)
    s.section("Faire sortir Nina")
    s.para("Lu devant la file, le bon de figuration aide à obtenir l’ouverture de la cour. Une action à C ouvre le rideau et expose Irène aux invités. Un échange public peut libérer Nina contre un volontaire. Si son visage et son nom sont diffusés, Irène abandonne.")
    s.finish()

    s.start("Pièces du dossier", "ACCESSOIRES JOUEURS", "Découper chaque pièce et la remettre quand elle apparaît en jeu.")
    evidence = [
        ("01   /   Exemplaire du participant", "Feuillet rouge", "« J’ai été informé que les acquéreurs reçoivent ma photographie et que cette chasse peut entraîner ma mort. Je demande le versement de l’avance avant l’ouverture de la manche. »", "Signature manuscrite  A. Sorne     •     Empreinte rouge au bas de la page"),
        ("02   /   Velvet · Direction juridique", "Contrat de travail, article 17", "« Toute transmission à un tiers d’un dossier de concession constitue une rupture de la clause de non-concurrence. Velvet peut dès lors inscrire la personne salariée à son programme de chasse et céder son portrait aux acquéreurs. »", "Édith Varenne, juriste   •   Avis au verso : envoi au Cabinet bloqué à 18 h 42. Article 17 exécuté. Lot des Verrières attribué à Mue."),
        ("03   /   Vestiaire du casting", "Bon de retrait nº 61", "« Remettre un manteau à carreaux à la personne portant le double orange. Effet signalé dans la poche droite : un jeu de clés. »", "Nina Bel     •     Badge de figuration rendu     •     Retrait au comptoir"),
    ]
    for index, (ref, title, excerpt, signature) in enumerate(evidence):
        s.text(L, s.y-10, ref, 10, True, ACCENT)
        s.y -= 23
        s.section(title)
        s.para(excerpt, 12, 17, 12)
        s.para(signature, 10, 14, 8, MUTED)
        if index < 2:
            s.c.setDash([3, 5])
            s.rule(s.y-10)
            s.c.setDash([])
            s.y -= 38
    s.finish("Accessoires joueurs")
    s.c.save()


if __name__ == "__main__":
    build()
