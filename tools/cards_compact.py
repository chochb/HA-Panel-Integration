#!/usr/bin/env python3
"""Build docs/wiki/Cards.md (and Cards.<lang>.md) in the compact wiki layout from the generated card list.

Usage: python3 tools/cards_compact.py <cards_wiki.md from chochb/HA-Panel tools/cards_wiki.py>
Keeps the generated list unchanged (English: card types and option keys); adds the short top part per language and
folds each group into <details>.
"""
import pathlib, re, sys

WIKI = pathlib.Path(__file__).resolve().parent.parent / "docs/wiki"
REQ = "https://github.com/chochb/HA-Panel/issues/new?template=card_request.yml"
T = {
    "en": dict(title="Supported cards", lead="HA Panel draws **{n} card types** natively: Home Assistant cards, popular HACS cards and M3 Cards.",
               check="Check your dashboard", s1="Assign the dashboard to a display.",
               s2="Open **HA Panel** › display › **System › Diagnostics**: *Issues* lists every card or option the app does not draw.",
               s3="Look the card up below; replace it (e.g. by a tile) or ignore the issue.",
               tip="`card_mod` styles work on all native cards (also Jinja templates and icon styles).",
               typ="Typical situations", if_="If …", then="then …",
               r1=("a card type is listed below", "it is drawn natively, like in the browser"),
               r2=("an option is under *Partly*", "it works with the limitation in the note"),
               r3=("an option is under *Ignored*", "it makes no sense on a wall display and causes no issue"),
               rc=('an option is under *Ignored*', 'it makes no sense on a wall display and causes no finding'),
               r4=("a card is missing", f"open a [card request]({REQ}) or see [Contributing cards](Contributing-Cards.md)"),
               how="How to read the list", lang=None,
               gen="Generated from the app source; latest stable app version: **{v}**. Cards marked *(beta)* are only in the beta channel so far."),
    "de": dict(title="Unterstützte Karten", lead="HA Panel zeichnet **{n} Kartentypen** nativ: Home-Assistant-Karten, beliebte HACS-Karten und M3 Cards.",
               check="Dashboard prüfen", s1="Das Dashboard einem Display zuweisen.",
               s2="**HA Panel** › Display › **System › Diagnose** öffnen: *Befunde* listet jede Karte und Option, die die App nicht zeichnet.",
               s3="Die Karte unten nachschlagen; ersetzen (z. B. durch eine Kachel) oder den Befund ignorieren.",
               tip="`card_mod`-Stile wirken auf allen nativen Karten (auch Jinja-Templates und Symbolstile).",
               typ="Typische Fälle", if_="Wenn …", then="dann …",
               r1=("ein Kartentyp unten steht", "wird er nativ gezeichnet, wie im Browser"),
               r2=("eine Option unter *Partly* steht", "funktioniert sie mit der Einschränkung im Hinweis"),
               r3=("eine Option unter *Ignored* steht", "ist sie auf einem Wanddisplay sinnlos und erzeugt keinen Befund"),
               rc=('eine Option unter *Ignored* steht', 'ist sie auf einem Wanddisplay sinnlos und erzeugt keinen Befund'),
               r4=("eine Karte fehlt", f"eine [Kartenanfrage]({REQ}) öffnen oder [Karten beitragen](Contributing-Cards.md) lesen"),
               how="So liest du die Liste", lang="Die Liste kommt direkt aus dem App-Code und ist daher auf Englisch.",
               gen="Aus dem App-Code erzeugt; neueste stabile App-Version: **{v}**. Mit *(beta)* markierte Karten gibt es bisher nur im Beta-Kanal."),
    "fr": dict(title="Cartes prises en charge", lead="HA Panel dessine **{n} types de cartes** en natif : cartes Home Assistant, cartes HACS populaires et M3 Cards.",
               check="Vérifier votre tableau de bord", s1="Attribuez le tableau de bord à un panneau.",
               s2="Ouvrez **HA Panel** › panneau › **Système › Diagnostic** : *Problèmes* liste chaque carte ou option que l’app ne dessine pas.",
               s3="Cherchez la carte ci-dessous ; remplacez-la (p. ex. par une tuile) ou ignorez le problème.",
               tip="Les styles `card_mod` fonctionnent sur toutes les cartes natives (y compris modèles Jinja et styles d’icône).",
               typ="Cas typiques", if_="Si …", then="alors …",
               r1=("un type de carte figure ci-dessous", "il est dessiné en natif, comme dans le navigateur"),
               r2=("une option est sous *Partly*", "elle fonctionne avec la limite indiquée"),
               r3=("une option est sous *Ignored*", "elle n’a pas de sens sur un écran mural et ne crée pas de problème"),
               rc=('une option est sous *Ignored*', 'elle n’a pas de sens sur un écran mural et ne crée pas de constat'),
               r4=("une carte manque", f"ouvrez une [demande de carte]({REQ}) ou voyez [Contribuer des cartes](Contributing-Cards.md)"),
               how="Comment lire la liste", lang="La liste vient directement du code de l’app ; elle est donc en anglais.",
               gen="Généré depuis le code de l’app ; dernière version stable : **{v}**. Les cartes marquées *(beta)* ne sont pour l’instant que dans le canal bêta."),
    "nl": dict(title="Ondersteunde kaarten", lead="HA Panel tekent **{n} kaarttypen** native: Home Assistant-kaarten, populaire HACS-kaarten en M3 Cards.",
               check="Je dashboard controleren", s1="Wijs het dashboard toe aan een display.",
               s2="Open **HA Panel** › display › **Systeem › Diagnose**: *Problemen* toont elke kaart of optie die de app niet tekent.",
               s3="Zoek de kaart hieronder op; vervang hem (bijv. door een tegel) of negeer het probleem.",
               tip="`card_mod`-stijlen werken op alle native kaarten (ook Jinja-templates en icoonstijlen).",
               typ="Typische situaties", if_="Als …", then="dan …",
               r1=("een kaarttype hieronder staat", "wordt het native getekend, zoals in de browser"),
               r2=("een optie onder *Partly* staat", "werkt ze met de beperking uit de notitie"),
               r3=("een optie onder *Ignored* staat", "heeft ze geen zin op een wanddisplay en geeft ze geen probleem"),
               rc=('een optie onder *Ignored* staat', 'heeft ze geen zin op een wanddisplay en geeft ze geen bevinding'),
               r4=("een kaart ontbreekt", f"open een [kaartverzoek]({REQ}) of zie [Kaarten bijdragen](Contributing-Cards.md)"),
               how="Zo lees je de lijst", lang="De lijst komt rechtstreeks uit de app-code en is daarom in het Engels.",
               gen="Gegenereerd uit de app-code; nieuwste stabiele app-versie: **{v}**. Kaarten met *(beta)* zitten voorlopig alleen in het bètakanaal."),
    "es": dict(title="Tarjetas compatibles", lead="HA Panel dibuja **{n} tipos de tarjeta** de forma nativa: tarjetas de Home Assistant, tarjetas HACS populares y M3 Cards.",
               check="Comprobar tu panel", s1="Asigna el panel de control a una pantalla.",
               s2="Abre **HA Panel** › pantalla › **Sistema › Diagnóstico**: *Problemas* lista cada tarjeta u opción que la app no dibuja.",
               s3="Busca la tarjeta abajo; sustitúyela (p. ej. por un mosaico) o ignora el problema.",
               tip="Los estilos `card_mod` funcionan en todas las tarjetas nativas (también plantillas Jinja y estilos de icono).",
               typ="Casos típicos", if_="Si …", then="entonces …",
               r1=("un tipo de tarjeta aparece abajo", "se dibuja de forma nativa, como en el navegador"),
               r2=("una opción está en *Partly*", "funciona con la limitación de la nota"),
               r3=("una opción está en *Ignored*", "no tiene sentido en una pantalla de pared y no genera problema"),
               rc=('una opción está en *Ignored*', 'no tiene sentido en una pantalla de pared y no genera hallazgo'),
               r4=("falta una tarjeta", f"abre una [solicitud de tarjeta]({REQ}) o mira [Contribuir tarjetas](Contributing-Cards.md)"),
               how="Cómo leer la lista", lang="La lista sale directamente del código de la app, por eso está en inglés.",
               gen="Generado a partir del código de la app; última versión estable: **{v}**. Las tarjetas marcadas *(beta)* solo están por ahora en el canal beta."),
    "it": dict(title="Card supportate", lead="HA Panel disegna in modo nativo **{n} tipi di card**: card di Home Assistant, card HACS diffuse e M3 Cards.",
               check="Controllare la plancia", s1="Assegna la plancia a un display.",
               s2="Apri **HA Panel** › display › **Sistema › Diagnostica**: *Problemi* elenca ogni card o opzione che l’app non disegna.",
               s3="Cerca la card qui sotto; sostituiscila (es. con un riquadro) o ignora il problema.",
               tip="Gli stili `card_mod` funzionano su tutte le card native (anche template Jinja e stili delle icone).",
               typ="Casi tipici", if_="Se …", then="allora …",
               r1=("un tipo di card è elencato sotto", "viene disegnato in modo nativo, come nel browser"),
               r2=("un’opzione è sotto *Partly*", "funziona con il limite indicato nella nota"),
               r3=("un’opzione è sotto *Ignored*", "non ha senso su un display a parete e non genera problemi"),
               rc=('un’opzione è sotto *Ignored*', 'non ha senso su un display a parete e non genera rilievi'),
               r4=("manca una card", f"apri una [richiesta card]({REQ}) o vedi [Contribuire card](Contributing-Cards.md)"),
               how="Come leggere l’elenco", lang="L’elenco viene direttamente dal codice dell’app, quindi è in inglese.",
               gen="Generato dal codice dell’app; ultima versione stabile: **{v}**. Le card con *(beta)* sono per ora solo nel canale beta."),
    "pl": dict(title="Obsługiwane karty", lead="HA Panel rysuje natywnie **{n} typów kart**: karty Home Assistant, popularne karty HACS i M3 Cards.",
               check="Sprawdź swój dashboard", s1="Przypisz dashboard do wyświetlacza.",
               s2="Otwórz **HA Panel** › wyświetlacz › **System › Diagnostyka**: *Problemy* wymieniają każdą kartę lub opcję, której aplikacja nie rysuje.",
               s3="Znajdź kartę poniżej; zastąp ją (np. kafelkiem) albo zignoruj problem.",
               tip="Style `card_mod` działają na wszystkich natywnych kartach (także szablony Jinja i style ikon).",
               typ="Typowe sytuacje", if_="Jeśli …", then="to …",
               r1=("typ karty jest na liście poniżej", "jest rysowany natywnie, jak w przeglądarce"),
               r2=("opcja jest w *Partly*", "działa z ograniczeniem z uwagi"),
               r3=("opcja jest w *Ignored*", "nie ma sensu na wyświetlaczu ściennym i nie tworzy problemu"),
               rc=('opcja jest w *Ignored*', 'nie ma sensu na wyświetlaczu ściennym i nie tworzy ustalenia'),
               r4=("brakuje karty", f"otwórz [prośbę o kartę]({REQ}) lub zobacz [Dodawanie kart](Contributing-Cards.md)"),
               how="Jak czytać listę", lang="Lista pochodzi wprost z kodu aplikacji, dlatego jest po angielsku.",
               gen="Wygenerowano z kodu aplikacji; najnowsza stabilna wersja: **{v}**. Karty oznaczone *(beta)* są na razie tylko w kanale beta."),
}

src = pathlib.Path(sys.argv[1]).read_text()
head, *groups = re.split(r"^## ", src, flags=re.M)
n = (re.search(r"\*\*(\d+) card types\*\*", head) or [None, "?"])[1]
v = (re.search(r"latest stable app version: \*\*([^*]+)\*\*", head) or [None, "?"])[1]
legend = "\n".join(l for l in head.splitlines() if l.startswith("- **"))
body = []
for g in groups:
    title, rest = g.split("\n", 1)
    rest = re.sub(r"^### ", "#### ", rest.strip(), flags=re.M)
    body += ["<details>", f"<summary>{title.strip()}</summary>", "", rest, "", "</details>", ""]
for lang, t in T.items():
    parts = [
        "<!-- Generated by tools/cards_compact.py from tools/cards_wiki.py (chochb/HA-Panel) – do not edit by hand. -->",
        f"# {t['title']}", "", t["lead"].format(n=n), "", f"## {t['check']}", "",
        f"1. {t['s1']}", f"2. {t['s2']}", f"3. {t['s3']}", "", "> [!TIP]", f"> {t['tip']}", "",
        f"## {t['typ']}", "", f"| {t['if_']} | {t['then']} |", "|---|---|",
        *[f"| {a} | {b} |" for a, b in (t["r1"], t["r2"], t["r3"], t["rc"], t["r4"])], "",
        "<details>", f"<summary>{t['how']}</summary>", "", *( [t["lang"], ""] if t["lang"] else [] ), legend, "",
        t["gen"].format(v=v), "", "</details>", "",
    ]
    name = "Cards.md" if lang == "en" else f"Cards.{lang}.md"
    (WIKI / name).write_text("\n".join(parts + body).rstrip() + "\n")
print(len(T), "languages,", len(groups), "groups")
