#!/usr/bin/env python3
"""Anatomically Detailed Multi-View Heart Atlas (6 Dedicated Views + Upgraded Coronary Plate).

Replaces the oversimplified schematic heart with medically proportioned, multi-curve
vector illustrations across 6 dedicated interactive views (viewBox 500 x 560):
  1. organs_heart_anterior    - External anterior sternocostal view (facies sternocostalis)
  2. organs_heart_posterior   - External posterior base & diaphragmatic view
  3. organs_heart_section     - Frontal / coronal internal chamber & valve cutaway
  4. organs_heart_wall_layers - Magnified 4-layer heart wall & pericardium cutaway
  5. organs_heart_conduction  - Cardiac electrical conduction system
  6. organs_heart_coronary    - Coronary arterial & cardiac venous circulation
  +  arteries_coronary        - Upgraded coronary plate for the Arterial System module

All geometries use smooth anatomical cubic Beziers, subject-perspective laterality,
3D tubular vessel orifices, realistic asymmetric LV/RV myocardial thickness,
explicit semilunar & atrioventricular valves, papillary muscles, chordae tendineae,
trabeculae carneae, and layered under/over context shading (`aboveElements: true/false`).
"""

import re
from typing import Dict, List, Optional, Tuple

HEART_VIEWBOX = (0, 0, 500, 560)

HEART_PLATE_DEFINITIONS = [
    ("organs_heart_anterior", "Srdce – přední pohled", "organs", "Organs", "anterior", ["superficial"], "superficial", "thorax", "neutral", HEART_VIEWBOX),
    ("organs_heart_posterior", "Srdce – zadní pohled", "organs", "Organs", "posterior", ["superficial"], "superficial", "thorax", "neutral", HEART_VIEWBOX),
    ("organs_heart_section", "Srdce – vnitřní řez", "organs", "Organs", "coronal_section", ["internal"], "internal", "thorax", "neutral", HEART_VIEWBOX),
    ("organs_heart_wall_layers", "Srdce – vrstvy stěny a osrdečník", "organs", "Organs", "cross_section", ["internal"], "internal", "thorax", "neutral", HEART_VIEWBOX),
    ("organs_heart_conduction", "Srdce – převodní systém", "organs", "Organs", "diagram", ["internal"], "internal", "thorax", "neutral", HEART_VIEWBOX),
    ("organs_heart_coronary", "Srdce – věnčité cévy", "organs", "Organs", "anterior", ["superficial"], "superficial", "thorax", "neutral", HEART_VIEWBOX),
]

HEART_CUSTOM_PLATE_IDS = {p[0] for p in HEART_PLATE_DEFINITIONS} | {"arteries_coronary"}

HEART_SHARED_VESSEL_MODULES: Dict[str, List[str]] = {
    "aorta_ascendens": ["arteries", "organs"],
    "arcus_aortae": ["arteries", "organs"],
    "truncus_pulmonalis": ["arteries", "organs"],
    "v_cava_superior": ["veins", "organs"],
    "v_cava_inferior": ["veins", "organs"],
    "vv_pulmonales": ["veins", "organs"],
    "a_coronaria_dextra": ["arteries", "organs"],
    "a_coronaria_sinistra": ["arteries", "organs"],
    "ramus_interventricularis_anterior": ["arteries", "organs"],
    "ramus_circumflexus": ["arteries", "organs"],
    "ramus_interventricularis_posterior": ["arteries", "organs"],
    "ramus_marginalis_dexter": ["arteries", "organs"],
    "sinus_coronarius": ["veins", "organs"],
}

HEART_NEW_STRUCTURES = [
    ("apex_cordis", ["organs"], ["thorax"], "Hrot srdce", "Apex cordis", "Apex of heart",
     ["Srdeční hrot"], [], ["Cardiac apex"], "easy", "left_only", True, "cor",
     ["cor", "ventriculus_sinister", "sulcus_interventricularis_anterior"],
     "Hrot srdce (apex cordis) je kuželovitý dolní levý okraj srdce tvořený především silnou svalovinou levé komory (ventriculus sinister).",
     "Tvoří dolní konec srdeční osy; v 5. levém mezižebří v medioklavikulární čáře je hmatný hrotový úder (ictus cordis).",
     "Směřuje dolů, dopředu a doleva nad bránici.", []),

    ("basis_cordis", ["organs"], ["thorax"], "Báze srdce", "Basis cordis", "Base of heart",
     ["Srdeční báze"], [], ["Cardiac base"], "medium", "unpaired", True, "cor",
     ["cor", "atrium_sinistrum", "atrium_dextrum", "vv_pulmonales"],
     "Báze srdce (basis cordis) je horní zadní plocha srdce tvořená zejména levou srdeční síní (atrium sinistrum) a částí pravé síně, kudy vstupují a vystupují velké cévy.",
     "Ukotevuje srdce k velkým cévám zadního mezihrudí a směřuje k páteři.",
     "Horní zadní část srdce obrácená doprava, nahoru a dozadu.", []),

    ("auricula_dextra", ["organs"], ["thorax"], "Pravé ouško srdeční", "Auricula dextra", "Right auricle",
     ["Pravé ouško"], [], ["Right atrial appendage"], "medium", "right_only", True, "atrium_dextrum",
     ["atrium_dextrum", "aorta_ascendens", "sulcus_coronarius"],
     "Pravé ouško (auricula dextra) je trojúhelníkovitá svalnatá výchlipka pravé srdeční síně (atrium dextrum) s hřebenovitými svaly (musculi pectinati).",
     "Zvyšuje objemovou rezervu pravé síně a obklopuje kořen vzestupné aorty.",
     "Vybíhá vpřed a doleva nad začátkem vzestupné aorty a pravé věnčité tepny.", []),

    ("auricula_sinistra", ["organs"], ["thorax"], "Levé ouško srdeční", "Auricula sinistra", "Left auricle",
     ["Levé ouško"], [], ["Left atrial appendage"], "medium", "left_only", True, "atrium_sinistrum",
     ["atrium_sinistrum", "truncus_pulmonalis", "ramus_circumflexus"],
     "Levé ouško (auricula sinistra) je úzká vroubkovaná výchlipka levé srdeční síně (atrium sinistrum) vyklenující se na přední levý okraj srdce.",
     "Slouží jako objemová rezerva levé síně a produkuje natriuretický peptid.",
     "Vybíhá dopředu podél levého okraje plicního kmene (truncus pulmonalis).", []),

    ("sulcus_coronarius", ["organs"], ["thorax"], "Věnčitá brázda", "Sulcus coronarius", "Coronary sulcus",
     ["Atrioventrikulární brázda"], ["Sulcus atrioventricularis"], ["Atrioventricular groove"], "medium", "unpaired", True, "cor",
     ["a_coronaria_dextra", "ramus_circumflexus", "sinus_coronarius"],
     "Věnčitá brázda (sulcus coronarius) je okružní žlábek na povrchu srdce zevně oddělující srdeční síně od komor.",
     "Vede hlavní kmeny věnčitých tepen (arteria coronaria dextra, ramus circumflexus) a vzadu věnčitý splav (sinus coronarius).",
     "Obkružuje srdce šikmo mezi síněmi a komorami, přerušená vpředu výstupem velkých tepen.", []),

    ("sulcus_interventricularis_anterior", ["organs"], ["thorax"], "Přední mezikomorová brázda", "Sulcus interventricularis anterior", "Anterior interventricular sulcus",
     ["Přední mezikomorový žlábek"], [], ["Anterior interventricular groove"], "medium", "unpaired", True, "cor",
     ["ventriculus_dexter", "ventriculus_sinister", "ramus_interventricularis_anterior", "v_cardiaca_magna"],
     "Přední mezikomorová brázda (sulcus interventricularis anterior) je podélný žlábek na přední ploše srdce odpovídající uložení mezikomorové přepážky.",
     "Vymezuje hranici mezi pravou a levou komorou a vede přední mezikomorovou větev (RIA/LAD) s velkou srdeční žílou.",
     "Sestupuje šikmo po sternokostální ploše srdce směrem k zářezu u srdečního hrotu.", []),

    ("sulcus_interventricularis_posterior", ["organs"], ["thorax"], "Zadní mezikomorová brázda", "Sulcus interventricularis posterior", "Posterior interventricular sulcus",
     ["Zadní mezikomorový žlábek"], [], ["Posterior interventricular groove"], "hard", "unpaired", True, "cor",
     ["ventriculus_dexter", "ventriculus_sinister", "ramus_interventricularis_posterior", "v_cardiaca_media"],
     "Zadní mezikomorová brázda (sulcus interventricularis posterior) je žlábek na spodní brániční ploše srdce oddělující zadní stěny obou komor.",
     "Vede zadní mezikomorovou větev (ramus interventricularis posterior) a střední srdeční žílu (vena cardiaca media).",
     "Probíhá po brániční ploše srdce od věnčité brázdy směrem k srdečnímu hrotu.", []),

    ("a_pulmonalis_dextra", ["arteries", "organs"], ["thorax"], "Pravá plicní tepna", "Arteria pulmonalis dextra", "Right pulmonary artery",
     ["Pravá plicnice"], [], [], "medium", "right_only", True, "truncus_pulmonalis",
     ["truncus_pulmonalis", "a_pulmonalis_sinistra", "pulmo_dexter"],
     "Pravá plicní tepna (arteria pulmonalis dextra) je delší pravá větev plicního kmene (truncus pulmonalis) probíhající za vzestupnou aortou a horní dutou žílou.",
     "Přivádí odkysličenou krev z pravé komory do pravé plíce k okysličení.",
     "Vystupuje z rozdvojení plicního kmene pod obloukem aorty směrem k pravému plicnímu hilu.", []),

    ("a_pulmonalis_sinistra", ["arteries", "organs"], ["thorax"], "Levá plicní tepna", "Arteria pulmonalis sinistra", "Left pulmonary artery",
     ["Levá plicnice"], [], [], "medium", "left_only", True, "truncus_pulmonalis",
     ["truncus_pulmonalis", "a_pulmonalis_dextra", "pulmo_sinister"],
     "Levá plicní tepna (arteria pulmonalis sinistra) je kratší levá větev plicního kmene (truncus pulmonalis) spojená s obloukem aorty vazem ligamentum arteriosum.",
     "Přivádí odkysličenou krev z pravé komory do levé plíce.",
     "Směřuje z rozdvojení plicního kmene šikmo doleva k levému plicnímu hilu.", []),

    ("septum_interatriale", ["organs"], ["thorax"], "Mezisíňová přepážka", "Septum interatriale", "Interatrial septum",
     ["Síňová přepážka"], [], ["Atrial septum"], "medium", "unpaired", True, "cor",
     ["atrium_dextrum", "atrium_sinistrum", "fossa_ovalis"],
     "Mezisíňová přepážka (septum interatriale) je tenká svalově vazivová stěna oddělující pravou a levou srdeční síň; na její pravé straně leží oválná jáma (fossa ovalis).",
     "Odděluje odkysličenou krev pravé síně od okysličené krve levé síně.",
     "Mezi pravou a levou srdeční síní v horní části srdce.", []),

    ("fossa_ovalis", ["organs"], ["thorax"], "Oválná jáma", "Fossa ovalis", "Oval fossa",
     ["Fossa ovalis"], [], ["Fossa ovalis"], "hard", "right_only", True, "septum_interatriale",
     ["septum_interatriale", "atrium_dextrum"],
     "Oválná jáma (fossa ovalis) je oválná vkleslina v mezisíňové přepážce (septum interatriale), která je pozůstatkem fetálního oválného okénka (foramen ovale).",
     "Dokumentuje fetální zkrat, jímž krev před narozením obcházela nefunkční plicní oběh.",
     "Na pravé straně mezisíňové přepážky uvnitř pravé srdeční síně.", []),

    ("trabeculae_carneae", ["organs"], ["thorax"], "Svalové trámce komor", "Trabeculae carneae", "Trabeculae carneae",
     ["Trabekuly komor"], [], ["Fleshy trabeculae"], "hard", "unpaired", True, "cor",
     ["ventriculus_dexter", "ventriculus_sinister", "myocardium", "endocardium"],
     "Svalové trámce (trabeculae carneae) jsou nepravidelné svalové valy a můstky vystupující z vnitřní plochy svaloviny pravé i levé srdeční komory.",
     "Zpevňují stěnu komor, zabraňují přisátí stěn při systole a optimalizují proudění krve.",
     "Vnitřní povrch obou srdečních komor pod endokardem, nejvýrazněji směrem k hrotu.", []),

    ("musculi_papillares", ["organs"], ["thorax"], "Papilární svaly", "Musculi papillares", "Papillary muscles",
     ["Bradavkovité svaly"], [], ["Papillary muscles"], "medium", "unpaired", True, "cor",
     ["chordae_tendineae", "valva_tricuspidalis", "valva_mitralis", "ventriculus_sinister"],
     "Papilární svaly (musculi papillares) jsou kuželovité výběžky komorového myokardu vyčnívající do dutiny obou komor a napojené šlašinkami na cípy chlopní.",
     "Svým stahem při systole napínají šlašinky a brání překlopení cípatých chlopní zpět do síní.",
     "Vyrůstají ze stěn a hrotové oblasti pravé i levé srdeční komory.", []),

    ("chordae_tendineae", ["organs"], ["thorax"], "Šlašinky srdeční", "Chordae tendineae", "Chordae tendineae",
     ["Šlašinky"], [], ["Tendinous cords"], "medium", "unpaired", True, "cor",
     ["musculi_papillares", "valva_tricuspidalis", "valva_mitralis"],
     "Šlašinky (chordae tendineae) jsou pevné kolagenní provazce spojující vrcholy papilárních svalů (musculi papillares) s okraji cípů trojcípé a mitrální chlopně.",
     "Mechanicky ukotvují cípaté chlopně a zamezují zpětnému toku (regurgitaci) krve do síní během systoly.",
     "Rozpínají se uvnitř pravé a levé komory mezi papilárními svaly a cípy atrioventrikulárních chlopní.", []),

    ("valva_tricuspidalis", ["organs"], ["thorax"], "Trojcípá chlopeň", "Valva tricuspidalis", "Tricuspid valve",
     ["Pravá atrioventrikulární chlopeň"], ["Valva atrioventricularis dextra"], ["Right atrioventricular valve"], "easy", "right_only", True, "cor",
     ["atrium_dextrum", "ventriculus_dexter", "chordae_tendineae", "musculi_papillares"],
     "Trojcípá chlopeň (valva tricuspidalis) je pravá síňokomorová chlopeň složená ze tří cípů (předního, zadního a septálního) ukotvených šlašinkami.",
     "Propouští odkysličenou krev z pravé síně do pravé komory a při systole brání jejímu návratu.",
     "V pravém síňokomorovém ústí (ostium atrioventriculare dextrum) mezi pravou síní a komorou.", []),

    ("valva_mitralis", ["organs"], ["thorax"], "Mitrální (dvojcípá) chlopeň", "Valva mitralis", "Mitral valve",
     ["Dvojcípá chlopeň", "Mitrální chlopeň"], ["Valva bicuspidalis", "Valva atrioventricularis sinistra"], ["Bicuspid valve"], "easy", "left_only", True, "cor",
     ["atrium_sinistrum", "ventriculus_sinister", "chordae_tendineae", "musculi_papillares"],
     "Mitrální neboli dvojcípá chlopeň (valva mitralis, valva bicuspidalis) je levá síňokomorová chlopeň tvořená předním a zadním cípem.",
     "Usměrňuje průtok okysličené krve z levé síně do levé komory a odolává vysokému systolickému tlaku.",
     "V levém síňokomorovém ústí mezi levou síní a levou komorou.", []),

    ("valva_aortae", ["organs"], ["thorax"], "Aortální chlopeň", "Valva aortae", "Aortic valve",
     ["Poloměsíčitá chlopeň aorty"], [], ["Aortic semilunar valve"], "easy", "unpaired", True, "cor",
     ["ventriculus_sinister", "aorta_ascendens", "a_coronaria_dextra", "a_coronaria_sinistra"],
     "Aortální chlopeň (valva aortae) je poloměsíčitá chlopeň tvořená třemi kapsovitými cípy (valvulae semilunares) na začátku vzestupné aorty.",
     "Otevírá se při vypuzování krve z levé komory do aorty a v diastole brání zpětnému toku do komory.",
     "Na rozhraní výtokového traktu levé komory a kořene vzestupné aorty.", []),

    ("valva_trunci_pulmonalis", ["organs"], ["thorax"], "Plicnicová chlopeň", "Valva trunci pulmonalis", "Pulmonary valve",
     ["Pulmonální chlopeň"], ["Valva pulmonalis"], ["Pulmonary semilunar valve"], "medium", "unpaired", True, "cor",
     ["ventriculus_dexter", "truncus_pulmonalis"],
     "Plicnicová chlopeň (valva trunci pulmonalis) je poloměsíčitá chlopeň tvořená třemi kapsovitými cípy v ústí plicního kmene.",
     "Propouští odkysličenou krev z pravé komory do plicního kmene a brání zpětnému toku během diastoly.",
     "V horním výtokovém traktu pravé komory (conus arteriosus) na začátku plicního kmene.", []),

    ("endocardium", ["organs"], ["thorax"], "Endokard", "Endocardium", "Endocardium",
     ["Vnitřní výstelka srdce"], [], [], "medium", "unpaired", True, "cor",
     ["myocardium", "epicardium", "pericardium", "trabeculae_carneae"],
     "Endokard (endocardium) je nejvnitřnější hladká vrstva srdeční stěny tvořená endotelem a tenkým subendoteliálním vazivem; pokrývá i srdeční chlopně.",
     "Vytváří hladký nesmáčivý povrch pro proudící krev a snižuje riziko srážení krve v srdečních dutinách.",
     "Vystýlá všechny čtyři dutiny srdce, chlopně i svalové trámce.", []),

    ("myocardium", ["organs"], ["thorax"], "Myokard", "Myocardium", "Myocardium",
     ["Srdeční svalovina"], [], ["Heart muscle layer"], "easy", "unpaired", True, "cor",
     ["endocardium", "epicardium", "ventriculus_sinister", "septum_interventriculare"],
     "Myokard (myocardium) je nejmohutnější střední svalová vrstva srdeční stěny tvořená spirálně uspořádanou příčně pruhovanou srdeční svalovinou (kardiomyocyty).",
     "Generuje mechanickou stahovou sílu srdeční pumpy; v levé komoře je zhruba třikrát silnější než v pravé.",
     "Střední vrstva stěny srdce mezi endokardem a epikardem.", []),

    ("epicardium", ["organs"], ["thorax"], "Epikard", "Epicardium", "Epicardium",
     ["Viscerální list osrdečníku"], ["Lamina visceralis pericardii serosi"], ["Visceral pericardium"], "medium", "unpaired", True, "cor",
     ["pericardium", "myocardium", "a_coronaria_dextra", "a_coronaria_sinistra"],
     "Epikard (epicardium) je zevní serózní vrstva srdeční stěny odpovídající viscerálnímu listu osrdečníku (pericardium), pod níž leží subepikardiální tuk a věnčité cévy.",
     "Chrání zevní povrch myokardu, tvoří kluzkou plochu v perikardiální dutině a obklopuje věnčité tepny.",
     "Na vnějším povrchu myokardu pod perikardiální dutinou.", []),

    ("v_cardiaca_magna", ["veins", "organs"], ["thorax"], "Velká srdeční žíla", "Vena cardiaca magna", "Great cardiac vein",
     ["Velká věnčitá žíla"], ["Vena interventricularis anterior"], [], "hard", "left_only", True, "sinus_coronarius",
     ["sinus_coronarius", "ramus_interventricularis_anterior", "sulcus_interventricularis_anterior"],
     "Velká srdeční žíla (vena cardiaca magna) je hlavní přítok věnčitého splavu (sinus coronarius), která vystupuje v přední mezikomorové brázdě vedle tepny RIA/LAD.",
     "Odvádí odkysličenou krev z přední stěny obou komor a levé síně do věnčitého splavu.",
     "Stoupá po přední ploše srdce v sulcus interventricularis anterior a stáčí se doleva do věnčité brázdy.", []),

    ("v_cardiaca_media", ["veins", "organs"], ["thorax"], "Střední srdeční žíla", "Vena cardiaca media", "Middle cardiac vein",
     ["Zadní mezikomorová žíla"], ["Vena interventricularis posterior"], [], "hard", "unpaired", True, "sinus_coronarius",
     ["sinus_coronarius", "ramus_interventricularis_posterior", "sulcus_interventricularis_posterior"],
     "Střední srdeční žíla (vena cardiaca media) probíhá v zadní mezikomorové brázdě po brániční ploše srdce a vlévá se do věnčitého splavu.",
     "Odvádí žilní krev ze zadní stěny komor a zadní části mezikomorové přepážky.",
     "Na zadní brániční ploše srdce v sulcus interventricularis posterior.", []),

    ("nodus_sinuatrialis", ["organs"], ["thorax"], "Sinoatriální uzel (SA uzel)", "Nodus sinuatrialis", "Sinoatrial node",
     ["SA uzel", "Keithův-Flackův uzel"], ["Nodus sinoatrialis"], ["SA node", "Sinus node"], "medium", "right_only", True, "cor",
     ["atrium_dextrum", "v_cava_superior", "nodus_atrioventricularis"],
     "Sinoatriální uzel (nodus sinuatrialis) je primární udavatel srdečního rytmu (pacemaker) složený ze specializovaných buněk převodního systému v horní stěně pravé síně.",
     "Spontánně generuje elektrické vzruchy (obvykle 60–80/min), které zahajují každou srdeční revoluci.",
     "V horní zadní stěně pravé srdeční síně těsně pod ústím horní duté žíly.", []),

    ("nodus_atrioventricularis", ["organs"], ["thorax"], "Atrioventrikulární uzel (AV uzel)", "Nodus atrioventricularis", "Atrioventricular node",
     ["AV uzel", "Aschoffův-Tawarův uzel"], [], ["AV node"], "medium", "unpaired", True, "cor",
     ["nodus_sinuatrialis", "fasciculus_atrioventricularis", "septum_interatriale"],
     "Atrioventrikulární uzel (nodus atrioventricularis) je převodní uzel uložený v dolní části mezisíňové přepážky nad úponem trojcípé chlopně.",
     "Krátce zpomaluje převod vzruchu ze síní na komory, aby se komory stihly dokonale naplnit krví.",
     "V dolní části pravé strany mezisíňové přepážky (Kochův trojúhelník) poblíž ústí věnčitého splavu.", []),

    ("fasciculus_atrioventricularis", ["organs"], ["thorax"], "Hisův svazek", "Fasciculus atrioventricularis", "Atrioventricular bundle (Bundle of His)",
     ["Atrioventrikulární svazek"], ["Truncus fasciculi atrioventricularis"], ["Bundle of His"], "medium", "unpaired", True, "cor",
     ["nodus_atrioventricularis", "crura_fasciculi_atrioventricularis", "septum_interventriculare"],
     "Hisův svazek (fasciculus atrioventricularis) je jediný fyziologický elektrický můstek vedoucí vzruch přes vazivový srdeční skelet ze síní do komor.",
     "Převádí elektrický impuls z AV uzlu do horní části mezikomorové přepážky, kde se dělí na Tawarova raménka.",
     "Prochází blanitou částí mezikomorové přepážky těsně pod AV uzlem.", []),

    ("crura_fasciculi_atrioventricularis", ["organs"], ["thorax"], "Tawarova raménka", "Crura fasciculi atrioventricularis", "Bundle branches",
     ["Pravé a levé Tawarovo raménko"], ["Crus dextrum et sinistrum"], ["Right and left bundle branches"], "hard", "unpaired", True, "cor",
     ["fasciculus_atrioventricularis", "rami_subendocardiales", "septum_interventriculare"],
     "Tawarova raménka (crura fasciculi atrioventricularis) jsou pravá a levá větev Hisova svazku sestupující po obou stranách mezikomorové přepážky směrem k hrotu.",
     "Rychle a synchronně rozvádějí elektrický vzruch k oběma srdečním komorám.",
     "Pod endokardem na pravé a levé ploše mezikomorové přepážky (septum interventriculare).", []),

    ("rami_subendocardiales", ["organs"], ["thorax"], "Purkyňova vlákna", "Rami subendocardiales", "Purkinje fibers",
     ["Subendokardiální větve"], ["Fibrae Purkinjenses"], ["Subendocardial conducting network"], "hard", "unpaired", True, "cor",
     ["crura_fasciculi_atrioventricularis", "myocardium", "endocardium"],
     "Purkyňova vlákna (rami subendocardiales) tvoří rozsáhlou síť silných vodivých kardiomyocytů pod endokardem stěn obou komor.",
     "Zajišťují bleskovou a koordinovanou depolarizaci komorového myokardu od hrotu směrem k bázi.",
     "Pod endokardem vnitřních stěn pravé i levé srdeční komory.", []),
]


# ---------------------------------------------------------------------------
# SVG Geometry & Bounding Box Helpers
# ---------------------------------------------------------------------------

_NUM_RE = re.compile(r"[-+]?(?:\d*\.\d+|\d+)")


def _compute_bbox(svg_path: str, pad: float = 4.0) -> Tuple[float, float, float, float]:
    nums = [float(n) for n in _NUM_RE.findall(svg_path)]
    xs = nums[0::2]
    ys = nums[1::2]
    if not xs or not ys:
        return (10.0, 10.0, 40.0, 40.0)
    min_x, max_x = min(xs) - pad, max(xs) + pad
    min_y, max_y = min(ys) - pad, max(ys) + pad
    return (
        round(min_x, 1),
        round(min_y, 1),
        round(max(12.0, max_x - min_x), 1),
        round(max(12.0, max_y - min_y), 1),
    )


def _oval(cx: float, cy: float, rx: float, ry: float) -> str:
    k = 0.5523
    return (
        f"M {cx - rx:.1f} {cy:.1f} "
        f"C {cx - rx:.1f} {cy - ry * k:.1f} {cx - rx * k:.1f} {cy - ry:.1f} {cx:.1f} {cy - ry:.1f} "
        f"C {cx + rx * k:.1f} {cy - ry:.1f} {cx + rx:.1f} {cy - ry * k:.1f} {cx + rx:.1f} {cy:.1f} "
        f"C {cx + rx:.1f} {cy + ry * k:.1f} {cx + rx * k:.1f} {cy + ry:.1f} {cx:.1f} {cy + ry:.1f} "
        f"C {cx - rx * k:.1f} {cy + ry:.1f} {cx - rx:.1f} {cy + ry * k:.1f} {cx - rx:.1f} {cy:.1f} Z"
    )


def _ctx(
    cid: str,
    svg_path: str,
    fill_hex: Optional[str] = None,
    stroke_hex: Optional[str] = None,
    stroke_width: float = 1.4,
    opacity: float = 0.25,
    above: bool = False,
) -> Dict:
    d = {
        "id": cid,
        "svgPath": svg_path,
        "fillHex": fill_hex,
        "strokeHex": stroke_hex,
        "strokeWidth": stroke_width,
        "opacity": opacity,
    }
    if above:
        d["aboveElements"] = True
    return d


def _el(
    plate_id: str,
    structure_id: str,
    svg_path: str,
    fill_hex: Optional[str],
    stroke_hex: str,
    label_anchor: Tuple[float, float],
    z_index: int,
    layer: str,
    side: str = "midline",
    kind: str = "filled_region",
    stroke_width: float = 1.6,
    hit_width: float = 0.0,
    fill_rule: str = "non_zero",
    suffix: str = "",
) -> Dict:
    eid = f"{structure_id}_{side}_{plate_id}{suffix}"
    pad = max(4.0, hit_width * 0.4) if kind in ("vessel_stroke", "nerve_stroke") else 3.0
    bx, by, bw, bh = _compute_bbox(svg_path, pad=pad)
    return {
        "id": eid,
        "structureId": structure_id,
        "side": side,
        "kind": kind,
        "svgPath": svg_path,
        "fillHex": fill_hex,
        "strokeHex": stroke_hex,
        "strokeWidth": stroke_width,
        "hitWidth": hit_width,
        "fillRule": fill_rule,
        "zIndex": z_index,
        "layer": layer,
        "labelAnchor": {"x": round(label_anchor[0], 1), "y": round(label_anchor[1], 1)},
        "boundingBox": {"x": bx, "y": by, "width": bw, "height": bh},
        "transform": None,
    }


# ---------------------------------------------------------------------------
# Shared Anatomical Silhouettes (True Oblique Medical Heart Proportions)
# ViewBox: 500 x 560, Cardiac Axis ~40° downward-left (viewer's right in anterior)
# ---------------------------------------------------------------------------

ANT_HEART_OUTLINE = (
    "M 182 192 "
    "C 146 200 112 240 108 292 "
    "C 104 344 128 398 182 436 "
    "C 228 468 286 494 334 498 "
    "C 362 500 378 480 384 446 "
    "C 394 392 388 320 364 262 "
    "C 346 218 310 188 264 182 "
    "C 234 178 206 184 182 192 Z"
)

POST_HEART_OUTLINE = (
    "M 318 192 "
    "C 354 200 388 240 392 292 "
    "C 396 344 372 398 318 436 "
    "C 272 468 214 494 166 498 "
    "C 138 500 122 480 116 446 "
    "C 106 392 112 320 136 262 "
    "C 154 218 190 188 236 182 "
    "C 266 178 294 184 318 192 Z"
)

ANT_AORTIC_ARCH_PATH = (
    "M 212 122 C 216 94 226 76 238 68 L 234 34 C 242 28 254 28 260 36 L 262 64 "
    "C 268 62 272 62 276 62 L 278 32 C 284 28 292 28 296 34 L 294 66 "
    "C 300 68 304 72 308 76 L 316 40 C 322 36 332 38 334 46 L 322 92 "
    "C 326 108 324 128 318 148 L 284 146 C 288 128 286 112 276 106 "
    "C 266 100 258 108 256 122 Z"
)


# ---------------------------------------------------------------------------
# VIEW 1: External Anterior Heart (Facies sternocostalis)
# ---------------------------------------------------------------------------

def _build_heart_anterior() -> Tuple[List[Dict], List[Dict]]:
    pid = "organs_heart_anterior"
    layer = "superficial"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Under-layer: soft pericardial reflection + descending thoracic aorta behind base
    ctx.append(_ctx(
        f"ctx_halo_{pid}",
        "M 178 184 C 138 194 100 238 96 294 C 92 350 118 408 176 448 "
        "C 224 480 286 508 338 510 C 370 512 390 488 396 450 "
        "C 406 392 400 316 374 256 C 354 210 314 178 264 172 Z",
        fill_hex="#64748B", stroke_hex="#94A3B8", stroke_width=1.2, opacity=0.11,
    ))
    ctx.append(_ctx(
        f"ctx_desc_aorta_{pid}",
        "M 278 120 C 296 142 300 212 296 276 L 266 276 C 270 212 266 148 254 128 Z",
        fill_hex="#8C2330", stroke_hex="#4D1119", stroke_width=1.2, opacity=0.58,
    ))
    # Ligamentum arteriosum (remnant of ductus arteriosus)
    ctx.append(_ctx(
        f"ctx_lig_arteriosum_{pid}",
        "M 268 124 C 270 136 274 146 278 154",
        fill_hex=None, stroke_hex="#D8CEBE", stroke_width=3.2, opacity=0.75, above=True,
    ))

    # Great Vessels
    els.append(_el(
        pid, "v_cava_inferior",
        "M 132 372 C 130 406 128 434 126 456 C 142 464 164 464 174 456 C 174 430 176 402 180 382 Z",
        "#3A5F8A", "#1C3554", (152, 428), z_index=6, layer=layer, side="midline", stroke_width=1.6,
    ))
    els.append(_el(
        pid, "v_cava_superior",
        "M 122 62 C 134 56 150 58 158 66 C 164 82 170 104 176 118 "
        "C 182 104 188 80 194 64 C 204 58 216 62 222 70 C 212 96 202 128 198 164 "
        "C 196 184 196 204 196 218 L 146 226 C 144 192 142 152 136 116 C 132 94 126 76 122 62 Z",
        "#426B9B", "#1E3A5C", (170, 146), z_index=12, layer=layer, side="midline", stroke_width=1.7,
    ))
    els.append(_el(
        pid, "a_pulmonalis_dextra",
        "M 110 156 C 140 150 186 148 228 152 L 228 182 C 186 180 142 184 112 190 "
        "C 104 178 104 166 110 156 Z",
        "#5274A6", "#253D61", (134, 170), z_index=9, layer=layer, side="right", stroke_width=1.5,
    ))
    els.append(_el(
        pid, "a_pulmonalis_sinistra",
        "M 268 152 C 306 148 344 150 378 158 C 386 168 384 184 374 192 "
        "C 340 184 304 182 268 186 Z",
        "#5274A6", "#253D61", (340, 170), z_index=14, layer=layer, side="left", stroke_width=1.5,
    ))
    els.append(_el(
        pid, "aorta_ascendens",
        "M 206 220 C 204 184 204 150 212 120 L 258 118 C 254 150 254 184 258 214 Z",
        "#C7343E", "#6E151C", (230, 166), z_index=15, layer=layer, side="midline", stroke_width=1.8,
    ))
    els.append(_el(
        pid, "arcus_aortae", ANT_AORTIC_ARCH_PATH,
        "#D23A44", "#70171E", (276, 86), z_index=16, layer=layer, side="midline", stroke_width=1.8,
    ))
    els.append(_el(
        pid, "truncus_pulmonalis",
        "M 218 252 C 220 218 228 186 244 156 C 256 144 274 144 288 152 "
        "C 292 164 290 178 282 188 C 272 204 266 226 266 254 Z",
        "#5C82B8", "#264066", (254, 198), z_index=20, layer=layer, side="midline", stroke_width=1.8,
    ))

    # Whole Heart Container
    els.append(_el(
        pid, "cor", ANT_HEART_OUTLINE,
        "#A3303C", "#59151E", (245, 345), z_index=2, layer=layer, side="midline", stroke_width=1.8,
    ))
    els.append(_el(
        pid, "basis_cordis",
        "M 186 198 C 228 188 278 188 322 206 C 328 218 322 232 308 236 "
        "C 272 224 228 224 192 234 C 180 224 178 208 186 198 Z",
        "#8F3346", "#4F1824", (256, 212), z_index=11, layer=layer, side="midline", stroke_width=1.3,
    ))
    els.append(_el(
        pid, "atrium_dextrum",
        "M 148 212 C 122 226 106 262 108 304 C 110 344 128 378 156 392 "
        "C 178 368 192 332 198 292 C 200 264 192 232 174 214 Z",
        "#8A3A58", "#4A1B2E", (142, 304), z_index=18, layer=layer, side="right", stroke_width=1.6,
    ))
    # Scalloped right auricle
    els.append(_el(
        pid, "auricula_dextra",
        "M 152 214 C 174 198 206 198 224 214 C 228 224 220 236 212 240 "
        "C 218 248 212 258 200 262 C 194 270 184 274 174 268 C 160 256 150 236 152 214 Z",
        "#9C4464", "#541E33", (188, 232), z_index=24, layer=layer, side="right", stroke_width=1.5,
    ))
    # Scalloped left auricle
    els.append(_el(
        pid, "auricula_sinistra",
        "M 284 206 C 312 204 338 216 352 238 C 350 252 338 262 324 264 "
        "C 316 270 302 270 294 260 C 282 246 278 224 284 206 Z",
        "#B84456", "#661E2A", (318, 238), z_index=22, layer=layer, side="left", stroke_width=1.5,
    ))
    els.append(_el(
        pid, "ventriculus_dexter",
        "M 196 266 C 216 250 248 248 272 260 C 282 318 294 388 318 468 "
        "C 268 476 206 452 154 402 C 166 364 184 316 196 266 Z",
        "#B43B4B", "#631A24", (226, 376), z_index=19, layer=layer, side="right", stroke_width=1.7,
    ))
    els.append(_el(
        pid, "ventriculus_sinister",
        "M 274 260 C 306 254 342 256 364 274 C 388 328 394 400 378 458 "
        "C 370 484 352 498 332 496 C 324 486 320 476 318 468 C 296 392 284 322 274 260 Z",
        "#C83E4C", "#6E1A24", (346, 368), z_index=19, layer=layer, side="left", stroke_width=1.7,
    ))
    # Smoothly blended anatomical apex cap (subtle darker-crimson stroke, no sharp horizontal crease)
    els.append(_el(
        pid, "apex_cordis",
        "M 314 468 C 330 468 350 462 370 452 C 368 482 352 498 332 497 C 322 494 316 482 314 468 Z",
        "#CE4250", "#8C2531", (342, 480), z_index=25, layer=layer, side="left", stroke_width=1.2,
    ))

    # Subepicardial adipose sulci (natural muted fat ochre, organically curved!)
    els.append(_el(
        pid, "sulcus_coronarius",
        "M 196 264 C 180 304 164 352 152 396",
        None, "#C7A254", (172, 330), z_index=28, layer=layer, side="midline",
        kind="vessel_stroke", stroke_width=4.4, hit_width=16.0,
    ))
    els.append(_el(
        pid, "sulcus_interventricularis_anterior",
        "M 272 260 C 280 318 296 386 318 464",
        None, "#C7A254", (296, 368), z_index=28, layer=layer, side="midline",
        kind="vessel_stroke", stroke_width=4.4, hit_width=16.0,
    ))

    # Anterior Epicardial Coronary Vessels
    els.append(_el(
        pid, "a_coronaria_dextra",
        "M 208 232 C 190 254 176 288 164 328 C 154 360 150 384 158 408",
        None, "#E32436", (166, 316), z_index=32, layer=layer, side="right",
        kind="vessel_stroke", stroke_width=3.2, hit_width=16.0,
    ))
    els.append(_el(
        pid, "a_coronaria_sinistra",
        "M 254 226 C 266 238 274 248 278 260",
        None, "#E32436", (268, 244), z_index=33, layer=layer, side="left",
        kind="vessel_stroke", stroke_width=3.6, hit_width=16.0,
    ))
    els.append(_el(
        pid, "ramus_interventricularis_anterior",
        "M 278 260 C 286 312 298 374 316 446 C 320 462 324 472 330 482 "
        "M 288 318 C 308 336 324 352 338 372 "
        "M 298 366 C 316 384 330 400 344 416",
        None, "#EB2639", (304, 378), z_index=34, layer=layer, side="left",
        kind="vessel_stroke", stroke_width=2.9, hit_width=16.0,
    ))
    els.append(_el(
        pid, "ramus_circumflexus",
        "M 278 260 C 310 260 342 268 366 286 C 374 294 378 304 380 318",
        None, "#DC2838", (346, 274), z_index=33, layer=layer, side="left",
        kind="vessel_stroke", stroke_width=2.7, hit_width=16.0,
    ))
    els.append(_el(
        pid, "v_cardiaca_magna",
        "M 326 454 C 310 386 296 320 286 266 C 312 264 342 272 362 288",
        None, "#3272C4", (312, 344), z_index=31, layer=layer, side="left",
        kind="vessel_stroke", stroke_width=2.3, hit_width=15.0,
    ))

    # Foreground 3D tubular vessel orifices (open cut lumens!) + helical myocardial fibers + specular highlights
    ctx.append(_ctx(
        f"ctx_ant_orifices_{pid}",
        _oval(247, 34, 11, 4.2) + " " + _oval(287, 32, 8.5, 3.6) + " " + _oval(325, 42, 8.5, 3.6),
        fill_hex="#69121B", stroke_hex="#E86D78", stroke_width=1.1, opacity=0.88, above=True,
    ))
    ctx.append(_ctx(
        f"ctx_ant_vein_orifices_{pid}",
        _oval(140, 62, 16, 4.6) + " " + _oval(208, 66, 13, 4.2) + " " + _oval(150, 456, 20, 5.2),
        fill_hex="#182F4D", stroke_hex="#7BA1CF", stroke_width=1.1, opacity=0.85, above=True,
    ))
    ctx.append(_ctx(
        f"ctx_ant_fibers_{pid}",
        "M 204 300 C 228 322 252 346 276 376 "
        "M 190 332 C 218 358 248 386 282 418 "
        "M 178 366 C 210 392 246 418 288 446 "
        "M 314 290 C 334 322 350 364 356 410 "
        "M 338 304 C 356 338 368 378 370 426",
        fill_hex=None, stroke_hex="#FFE0E3", stroke_width=1.1, opacity=0.22, above=True,
    ))
    ctx.append(_ctx(
        f"ctx_ant_highlights_{pid}",
        "M 222 208 C 220 176 222 146 230 120 "
        "M 234 94 C 248 76 272 74 294 86 "
        "M 238 240 C 240 208 248 180 260 160 "
        "M 162 206 C 160 172 158 134 150 96",
        fill_hex=None, stroke_hex="#FFFFFF", stroke_width=2.2, opacity=0.24, above=True,
    ))
    return ctx, els


# ---------------------------------------------------------------------------
# VIEW 2: External Posterior Heart (Basis cordis & Facies diaphragmatica)
# ---------------------------------------------------------------------------

def _build_heart_posterior() -> Tuple[List[Dict], List[Dict]]:
    pid = "organs_heart_posterior"
    layer = "superficial"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx(
        f"ctx_halo_{pid}",
        "M 322 184 C 362 194 400 238 404 294 C 408 350 382 408 324 448 "
        "C 276 480 214 508 162 510 C 130 512 110 488 104 450 "
        "C 94 392 100 316 126 256 C 146 210 186 178 236 172 Z",
        fill_hex="#64748B", stroke_hex="#94A3B8", stroke_width=1.2, opacity=0.11,
    ))
    # Descending thoracic aorta emerging behind left pulmonary artery
    ctx.append(_ctx(
        f"ctx_post_desc_aorta_{pid}",
        "M 168 144 L 204 146 L 198 214 L 164 214 Z",
        fill_hex="#9C2634", stroke_hex="#54121A", stroke_width=1.3, opacity=0.72,
    ))

    els.append(_el(
        pid, "arcus_aortae",
        "M 278 144 C 276 112 266 86 248 74 L 252 38 C 244 32 232 32 228 40 L 226 68 "
        "C 220 66 214 66 210 68 L 206 36 C 200 32 192 34 190 42 L 194 74 "
        "C 186 78 180 84 176 92 L 166 56 C 158 52 150 56 150 64 L 164 114 "
        "C 162 132 166 152 174 172 L 208 168 C 204 146 206 126 218 118 "
        "C 230 112 242 122 246 146 Z",
        "#D23A44", "#70171E", (214, 92), z_index=12, layer=layer, side="midline", stroke_width=1.8,
    ))
    els.append(_el(
        pid, "a_pulmonalis_dextra",
        "M 244 152 C 288 148 334 152 378 162 C 386 174 384 190 374 198 "
        "C 332 188 288 186 244 190 Z",
        "#5274A6", "#253D61", (328, 174), z_index=14, layer=layer, side="right", stroke_width=1.6,
    ))
    els.append(_el(
        pid, "a_pulmonalis_sinistra",
        "M 118 162 C 156 152 200 148 246 152 L 246 190 C 200 186 156 190 122 198 "
        "C 112 188 110 172 118 162 Z",
        "#5274A6", "#253D61", (164, 174), z_index=14, layer=layer, side="left", stroke_width=1.6,
    ))
    els.append(_el(
        pid, "v_cava_superior",
        "M 314 66 C 326 60 342 62 350 70 C 354 114 358 168 358 216 L 308 220 "
        "C 308 172 310 116 314 66 Z",
        "#426B9B", "#1E3A5C", (334, 134), z_index=16, layer=layer, side="midline", stroke_width=1.7,
    ))
    els.append(_el(
        pid, "v_cava_inferior",
        "M 304 338 C 322 336 346 340 358 348 C 358 386 356 420 352 448 "
        "C 336 456 314 456 302 446 C 302 414 304 378 304 338 Z",
        "#3A5F8A", "#1C3554", (330, 404), z_index=17, layer=layer, side="midline", stroke_width=1.7,
    ))

    els.append(_el(
        pid, "cor", POST_HEART_OUTLINE,
        "#9B2E3A", "#57151D", (255, 345), z_index=2, layer=layer, side="midline", stroke_width=1.8,
    ))
    els.append(_el(
        pid, "basis_cordis",
        "M 176 200 C 218 188 282 188 326 202 C 336 220 332 246 318 262 "
        "C 276 248 224 248 182 262 C 168 244 166 218 176 200 Z",
        "#8F3346", "#4F1824", (250, 214), z_index=10, layer=layer, side="midline", stroke_width=1.3,
    ))
    els.append(_el(
        pid, "atrium_sinistrum",
        "M 176 208 C 216 196 268 198 298 214 C 312 240 310 282 292 308 "
        "C 254 316 204 314 168 296 C 154 270 158 232 176 208 Z",
        "#BD4557", "#6B1E2B", (234, 256), z_index=20, layer=layer, side="left", stroke_width=1.7,
    ))
    els.append(_el(
        pid, "vv_pulmonales",
        "M 106 212 C 132 214 156 218 178 224 L 172 248 C 150 242 128 240 104 238 Z "
        "M 110 258 C 134 258 156 260 176 264 L 172 288 C 152 284 130 284 108 282 Z",
        "#CF4A58", "#731E29", (134, 248), z_index=22, layer=layer, side="left", stroke_width=1.5,
    ))
    els.append(_el(
        pid, "vv_pulmonales",
        "M 294 222 C 322 218 352 214 382 212 L 384 238 C 354 240 326 242 298 248 Z "
        "M 296 262 C 324 258 352 256 380 258 L 380 282 C 352 282 324 284 294 288 Z",
        "#CF4A58", "#731E29", (352, 248), z_index=22, layer=layer, side="right", stroke_width=1.5,
    ))
    els.append(_el(
        pid, "atrium_dextrum",
        "M 298 214 C 334 216 370 236 384 276 C 394 310 384 348 358 370 "
        "C 332 360 306 340 294 312 C 306 282 308 244 298 214 Z",
        "#8A3A58", "#4A1B2E", (346, 298), z_index=19, layer=layer, side="right", stroke_width=1.6,
    ))
    els.append(_el(
        pid, "ventriculus_sinister",
        "M 154 296 C 194 312 238 320 278 324 C 254 382 222 440 182 488 "
        "C 150 498 124 476 116 440 C 106 386 116 332 154 296 Z",
        "#C83E4C", "#6E1A24", (176, 398), z_index=19, layer=layer, side="left", stroke_width=1.7,
    ))
    els.append(_el(
        pid, "ventriculus_dexter",
        "M 278 324 C 314 334 344 352 362 374 C 344 418 298 456 232 480 "
        "C 210 486 194 490 182 488 C 222 440 254 382 278 324 Z",
        "#B43B4B", "#631A24", (278, 412), z_index=19, layer=layer, side="right", stroke_width=1.7,
    ))
    els.append(_el(
        pid, "apex_cordis",
        "M 130 454 C 150 462 170 468 186 468 C 184 484 176 496 164 497 C 144 498 130 482 130 454 Z",
        "#CE4250", "#8C2531", (158, 480), z_index=24, layer=layer, side="left", stroke_width=1.2,
    ))

    # Muted adipose sulci
    els.append(_el(
        pid, "sulcus_coronarius",
        "M 152 296 C 202 316 266 328 346 356",
        None, "#C7A254", (244, 322), z_index=27, layer=layer, side="midline",
        kind="vessel_stroke", stroke_width=4.8, hit_width=16.0,
    ))
    els.append(_el(
        pid, "sulcus_interventricularis_posterior",
        "M 278 328 C 254 380 226 434 190 480",
        None, "#C7A254", (236, 408), z_index=27, layer=layer, side="midline",
        kind="vessel_stroke", stroke_width=4.4, hit_width=16.0,
    ))

    # Coronary Sinus & posterior vessels
    els.append(_el(
        pid, "sinus_coronarius",
        "M 176 300 C 216 312 264 322 308 332 C 314 340 310 350 300 352 "
        "C 256 340 210 328 170 314 C 166 306 170 300 176 300 Z",
        "#2F64AD", "#173561", (240, 328), z_index=32, layer=layer, side="midline", stroke_width=1.6,
    ))
    els.append(_el(
        pid, "ramus_circumflexus",
        "M 136 286 C 162 296 196 306 226 312",
        None, "#E32436", (172, 298), z_index=33, layer=layer, side="left",
        kind="vessel_stroke", stroke_width=2.8, hit_width=16.0,
    ))
    els.append(_el(
        pid, "a_coronaria_dextra",
        "M 360 358 C 334 346 306 336 280 330",
        None, "#E32436", (328, 344), z_index=33, layer=layer, side="right",
        kind="vessel_stroke", stroke_width=3.0, hit_width=16.0,
    ))
    els.append(_el(
        pid, "ramus_interventricularis_posterior",
        "M 280 330 C 258 378 232 426 198 474",
        None, "#EB2639", (246, 398), z_index=34, layer=layer, side="midline",
        kind="vessel_stroke", stroke_width=2.9, hit_width=16.0,
    ))
    els.append(_el(
        pid, "v_cardiaca_media",
        "M 188 470 C 220 422 248 376 270 338",
        None, "#3272C4", (222, 418), z_index=31, layer=layer, side="midline",
        kind="vessel_stroke", stroke_width=2.4, hit_width=15.0,
    ))

    # Foreground 3D cut vessel orifices + shading
    ctx.append(_ctx(
        f"ctx_post_art_orifices_{pid}",
        _oval(240, 38, 10, 3.8) + " " + _oval(198, 37, 8, 3.4) + " " + _oval(158, 58, 8, 3.4) + " " +
        _oval(106, 225, 4.2, 11) + " " + _oval(109, 270, 4.2, 10.5) + " " +
        _oval(382, 225, 4.2, 11) + " " + _oval(380, 270, 4.2, 10.5),
        fill_hex="#69121B", stroke_hex="#E86D78", stroke_width=1.0, opacity=0.88, above=True,
    ))
    ctx.append(_ctx(
        f"ctx_post_vein_orifices_{pid}",
        _oval(332, 66, 17, 4.8) + " " + _oval(327, 448, 22, 5.2),
        fill_hex="#182F4D", stroke_hex="#7BA1CF", stroke_width=1.0, opacity=0.85, above=True,
    ))
    ctx.append(_ctx(
        f"ctx_post_fibers_{pid}",
        "M 142 350 C 168 372 194 394 218 422 "
        "M 134 388 C 162 410 186 432 208 456 "
        "M 268 374 C 296 390 322 406 340 424 "
        "M 334 100 L 336 196 M 214 106 C 232 94 252 100 264 122",
        fill_hex=None, stroke_hex="#FFFFFF", stroke_width=1.4, opacity=0.20, above=True,
    ))
    return ctx, els


# ---------------------------------------------------------------------------
# VIEW 3: Frontal / Coronal Internal Cutaway Section (REPLACES old organs_heart_section!)
# ---------------------------------------------------------------------------

def _build_heart_section() -> Tuple[List[Dict], List[Dict]]:
    pid = "organs_heart_section"
    layer = "internal"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx(
        f"ctx_pericardial_rim_{pid}",
        "M 176 184 C 136 194 98 238 94 294 C 90 350 116 408 174 448 "
        "C 224 482 288 508 340 512 C 372 514 392 488 398 450 "
        "C 408 392 402 316 376 254 C 356 208 316 178 264 172 Z",
        fill_hex="#94A3B8", stroke_hex="#CBD5E1", stroke_width=1.5, opacity=0.13,
    ))
    els.append(_el(
        pid, "cor", ANT_HEART_OUTLINE,
        "#A83442", "#59151E", (245, 456), z_index=2, layer=layer, side="midline", stroke_width=1.8,
    ))
    # Asymmetric cut myocardium wall (~3x thicker in LV than RV!)
    els.append(_el(
        pid, "myocardium",
        "M 128 320 C 126 374 156 420 212 456 C 258 484 310 502 344 498 "
        "C 374 494 388 466 390 422 C 392 364 382 308 360 264 "
        "L 336 276 C 352 318 358 368 354 416 C 350 452 338 466 318 466 "
        "C 282 464 234 446 190 416 C 154 390 140 356 142 322 Z",
        "#BD4250", "#691B25", (370, 396), z_index=8, layer=layer, side="midline", stroke_width=1.5,
    ))

    # Great Vessels Cut Open
    els.append(_el(
        pid, "v_cava_inferior",
        "M 134 380 C 132 412 130 438 128 458 C 144 466 164 466 174 458 C 174 434 176 406 180 384 Z",
        "#3A5F8A", "#1C3554", (152, 434), z_index=6, layer=layer, side="midline", stroke_width=1.6,
    ))
    els.append(_el(
        pid, "v_cava_superior",
        "M 128 62 C 142 56 164 56 176 64 C 178 106 180 156 182 212 L 138 220 "
        "C 136 164 134 110 128 62 Z",
        "#426B9B", "#1E3A5C", (158, 134), z_index=10, layer=layer, side="midline", stroke_width=1.7,
    ))
    els.append(_el(
        pid, "a_pulmonalis_dextra",
        "M 110 152 C 142 146 184 146 226 150 L 226 178 C 184 176 144 178 112 184 Z",
        "#5274A6", "#253D61", (130, 166), z_index=7, layer=layer, side="right", stroke_width=1.5,
    ))
    els.append(_el(
        pid, "a_pulmonalis_sinistra",
        "M 274 148 C 312 144 348 148 380 156 C 386 166 384 180 374 188 C 342 180 310 178 274 182 Z",
        "#5274A6", "#253D61", (346, 166), z_index=12, layer=layer, side="left", stroke_width=1.5,
    ))
    els.append(_el(
        pid, "aorta_ascendens",
        "M 228 282 C 222 230 220 170 224 122 L 266 118 C 262 168 264 226 274 282 Z",
        "#C7343E", "#6E151C", (244, 166), z_index=14, layer=layer, side="midline", stroke_width=1.7,
    ))
    els.append(_el(
        pid, "arcus_aortae",
        "M 224 122 C 228 92 238 74 250 66 L 246 34 C 254 28 266 28 272 36 L 274 62 "
        "C 280 60 284 60 288 62 L 290 32 C 296 28 304 28 308 34 L 306 66 "
        "C 312 68 316 72 320 76 L 328 40 C 334 36 344 38 346 46 L 334 92 "
        "C 338 108 336 128 330 146 L 296 144 C 300 126 298 110 288 104 "
        "C 278 98 268 106 266 120 Z",
        "#D23A44", "#70171E", (288, 84), z_index=15, layer=layer, side="midline", stroke_width=1.8,
    ))
    els.append(_el(
        pid, "truncus_pulmonalis",
        "M 206 264 C 210 226 222 186 244 154 C 258 142 276 144 290 152 "
        "C 292 164 288 178 280 188 C 266 206 254 234 250 264 Z",
        "#5C82B8", "#264066", (252, 198), z_index=16, layer=layer, side="midline", stroke_width=1.7,
    ))
    els.append(_el(
        pid, "vv_pulmonales",
        "M 342 214 C 366 210 388 208 408 210 L 408 232 C 388 232 366 234 344 238 Z "
        "M 348 248 C 370 246 390 246 408 250 L 406 270 C 388 268 368 268 348 272 Z",
        "#CF4A58", "#731E29", (382, 238), z_index=13, layer=layer, side="left", stroke_width=1.5,
    ))
    els.append(_el(
        pid, "vv_pulmonales",
        "M 118 228 C 132 224 146 222 158 222 L 158 240 C 146 240 132 242 118 246 Z",
        "#CF4A58", "#731E29", (134, 234), z_index=7, layer=layer, side="right", stroke_width=1.4,
    ))

    # 4 Realistic Chamber Cavities
    els.append(_el(
        pid, "atrium_dextrum",
        "M 142 216 C 118 232 112 268 118 308 C 122 336 138 356 164 360 "
        "C 188 356 204 334 210 302 C 214 270 206 236 186 218 C 172 210 154 210 142 216 Z",
        "#5B3559", "#2E1730", (156, 286), z_index=18, layer=layer, side="right", stroke_width=1.6,
    ))
    els.append(_el(
        pid, "atrium_sinistrum",
        "M 278 214 C 304 206 336 212 352 232 C 362 254 358 286 344 304 "
        "C 324 312 294 312 276 300 C 266 276 266 238 278 214 Z",
        "#8E2B3E", "#4A121E", (314, 258), z_index=18, layer=layer, side="left", stroke_width=1.6,
    ))
    els.append(_el(
        pid, "ventriculus_dexter",
        "M 164 344 C 194 334 222 310 230 278 C 242 296 248 334 256 376 "
        "C 262 406 272 432 282 448 C 244 446 196 426 162 396 C 148 380 150 356 164 344 Z",
        "#633252", "#33162A", (206, 386), z_index=18, layer=layer, side="right", stroke_width=1.6,
    ))
    els.append(_el(
        pid, "ventriculus_sinister",
        "M 278 308 C 304 306 332 308 346 322 C 354 356 352 404 340 444 "
        "C 332 458 320 464 310 456 C 296 422 284 374 276 332 C 274 322 274 314 278 308 Z",
        "#872335", "#470F1A", (316, 386), z_index=18, layer=layer, side="left", stroke_width=1.6,
    ))

    # Septa & Fossa Ovalis
    els.append(_el(
        pid, "septum_interatriale",
        "M 206 232 C 226 226 254 226 274 232 C 278 258 276 286 268 306 "
        "C 246 312 222 312 206 304 C 204 280 204 254 206 232 Z",
        "#B84A58", "#66202B", (240, 244), z_index=20, layer=layer, side="midline", stroke_width=1.5,
    ))
    els.append(_el(
        pid, "fossa_ovalis",
        "M 184 268 C 184 256 196 250 206 254 C 216 258 218 272 212 282 "
        "C 206 292 194 294 186 286 C 182 282 184 274 184 268 Z",
        "#7D4A6E", "#D9B8CE", (198, 272), z_index=24, layer=layer, side="right", stroke_width=1.5, hit_width=12.0,
    ))
    els.append(_el(
        pid, "septum_interventriculare",
        "M 238 304 C 254 300 268 302 278 310 C 284 358 296 410 314 456 "
        "C 304 464 290 464 280 454 C 266 418 252 366 238 304 Z",
        "#C44A58", "#691E28", (272, 386), z_index=22, layer=layer, side="midline", stroke_width=1.6,
    ))

    # All 4 Heart Valves (Ivory fibrous cusps with continuous annulus bridge & centered anchor on fill!)
    els.append(_el(
        pid, "valva_tricuspidalis",
        "M 154 334 C 166 346 178 358 184 374 C 190 356 196 344 202 336 "
        "C 210 348 218 360 226 372 C 232 354 234 336 228 320 "
        "C 204 328 178 332 154 334 Z",
        "#EFE6D5", "#8B775B", (184, 344), z_index=30, layer=layer, side="right", stroke_width=1.5, hit_width=14.0,
    ))
    els.append(_el(
        pid, "valva_mitralis",
        "M 278 302 C 282 322 288 340 296 358 C 304 342 308 330 314 322 "
        "C 320 330 326 344 336 358 C 344 338 346 318 342 300 "
        "C 322 304 298 304 278 302 Z",
        "#F2EAD9", "#8B775B", (296, 326), z_index=30, layer=layer, side="left", stroke_width=1.5, hit_width=14.0,
    ))
    els.append(_el(
        pid, "valva_trunci_pulmonalis",
        "M 208 262 C 214 274 226 274 230 262 C 234 274 246 274 252 258 "
        "C 242 252 218 252 208 262 Z",
        "#EDE3D0", "#7D6A50", (224, 262), z_index=32, layer=layer, side="midline", stroke_width=1.5, hit_width=14.0,
    ))
    els.append(_el(
        pid, "valva_aortae",
        "M 234 282 C 242 296 254 296 258 284 C 262 296 274 296 278 282 "
        "C 268 274 244 274 234 282 Z",
        "#F5EFE0", "#857154", (250, 284), z_index=32, layer=layer, side="midline", stroke_width=1.5, hit_width=14.0,
    ))

    # Subvalvular Apparatus: Chordae Tendineae, Papillary Muscles, Sculpted Trabeculae Carneae
    els.append(_el(
        pid, "chordae_tendineae",
        "M 182 370 L 176 402 M 186 368 L 194 402 M 220 368 L 216 406 M 226 366 L 236 404 "
        "M 294 352 L 296 394 M 300 350 L 308 394 M 330 352 L 328 394 M 336 350 L 340 392",
        None, "#EDE5D4", (306, 374), z_index=29, layer=layer, side="midline",
        kind="vessel_stroke", stroke_width=1.7, hit_width=15.0,
    ))
    els.append(_el(
        pid, "musculi_papillares",
        "M 168 410 C 174 394 186 394 196 410 C 194 422 178 424 168 410 Z "
        "M 210 422 C 218 400 232 400 242 424 C 234 434 218 434 210 422 Z "
        "M 290 412 C 296 386 310 386 316 414 C 310 428 296 428 290 412 Z "
        "M 322 414 C 328 386 340 386 346 412 C 340 428 326 428 322 414 Z",
        "#C94C5A", "#691E28", (304, 412), z_index=28, layer=layer, side="midline", stroke_width=1.4, hit_width=12.0,
    ))
    els.append(_el(
        pid, "trabeculae_carneae",
        "M 162 396 C 176 410 198 424 224 434 C 216 442 188 432 166 412 Z "
        "M 226 428 C 246 436 266 442 280 448 C 272 456 248 450 226 438 Z "
        "M 304 440 C 318 450 332 446 344 430 C 346 448 328 464 308 456 Z "
        "M 346 356 C 354 374 352 396 344 414 C 338 398 340 376 346 356 Z",
        "#B03D4C", "#5E1822", (240, 444), z_index=26, layer=layer, side="midline", stroke_width=1.3, hit_width=12.0,
    ))
    els.append(_el(
        pid, "apex_cordis",
        "M 312 478 C 330 480 350 474 366 462 C 362 490 348 502 328 498 C 318 495 314 486 312 478 Z",
        "#CE4250", "#8C2531", (336, 488), z_index=25, layer=layer, side="left", stroke_width=1.2,
    ))

    # Foreground 3D vessel orifices + subtle cut-surface sheen
    ctx.append(_ctx(
        f"ctx_sec_art_orifices_{pid}",
        _oval(259, 34, 11, 4.0) + " " + _oval(299, 32, 8.2, 3.5) + " " + _oval(337, 42, 8.2, 3.5) + " " +
        _oval(408, 221, 3.8, 10.5) + " " + _oval(407, 260, 3.8, 10.0),
        fill_hex="#69121B", stroke_hex="#E86D78", stroke_width=1.0, opacity=0.88, above=True,
    ))
    ctx.append(_ctx(
        f"ctx_sec_vein_orifices_{pid}",
        _oval(152, 62, 22, 5.0) + " " + _oval(152, 458, 20, 5.0),
        fill_hex="#182F4D", stroke_hex="#7BA1CF", stroke_width=1.0, opacity=0.85, above=True,
    ))
    ctx.append(_ctx(
        f"ctx_section_sheen_{pid}",
        "M 164 254 C 166 286 174 312 184 328 "
        "M 206 364 C 216 336 226 306 232 276 "
        "M 314 274 C 314 294 314 310 314 322 "
        "M 294 364 C 282 336 270 310 262 288",
        fill_hex=None, stroke_hex="#FFFFFF", stroke_width=1.5, opacity=0.20, above=True,
    ))
    return ctx, els


# ---------------------------------------------------------------------------
# VIEW 4: Heart Wall Layers & Pericardium (Magnified Cutaway Wedge)
# ---------------------------------------------------------------------------

def _build_heart_wall_layers() -> Tuple[List[Dict], List[Dict]]:
    pid = "organs_heart_wall_layers"
    layer = "internal"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Left contextual miniature heart locator with anatomical arch & SVC
    ctx.append(_ctx(
        f"ctx_mini_heart_{pid}",
        "M 74 206 C 56 212 42 234 40 264 C 38 294 52 326 82 346 "
        "C 108 362 138 376 164 378 C 178 378 186 368 188 350 "
        "C 194 320 190 280 176 248 C 166 222 146 206 120 202 Z",
        fill_hex="#A83442", stroke_hex="#D96B78", stroke_width=1.5, opacity=0.45,
    ))
    ctx.append(_ctx(
        f"ctx_mini_arch_{pid}",
        "M 96 204 C 98 176 108 158 124 156 C 142 156 150 172 146 204 L 130 204 "
        "C 132 184 128 174 120 174 C 114 174 112 186 112 204 Z",
        fill_hex="#C7343E", stroke_hex="#E06770", stroke_width=1.2, opacity=0.45,
    ))
    ctx.append(_ctx(
        f"ctx_mini_svc_{pid}",
        "M 60 212 L 60 158 L 80 158 L 80 206 Z M 98 214 C 102 192 114 180 138 180 L 138 194 C 122 194 114 202 112 214 Z",
        fill_hex="#4A72A6", stroke_hex="#7BA1CF", stroke_width=1.1, opacity=0.45,
    ))
    ctx.append(_ctx(
        f"ctx_zoom_frame_{pid}",
        "M 152 292 L 188 292 L 188 334 L 152 334 Z "
        "M 188 292 L 234 106 M 188 334 L 234 456",
        fill_hex=None, stroke_hex="#60A5FA", stroke_width=1.4, opacity=0.60,
    ))

    # 1. Pericardium (Fibrous pericardium + parietal serous layer)
    els.append(_el(
        pid, "pericardium",
        "M 234 106 C 248 102 264 102 278 106 L 278 456 C 264 460 248 460 234 456 Z",
        "#B8C4D4", "#5B6E87", (256, 200), z_index=14, layer=layer, side="midline", stroke_width=1.8,
    ))
    # Parietal serous lamina inner sheen line + Pericardial cavity (cavitas pericardiaca)
    ctx.append(_ctx(
        f"ctx_pericardial_cavity_{pid}",
        "M 278 110 L 292 110 L 292 452 L 278 452 Z",
        fill_hex="#0F172A", stroke_hex="#64748B", stroke_width=1.0, opacity=0.50,
    ))
    # 2. Epicardium (Visceral serous layer + subepicardial adipose tissue)
    els.append(_el(
        pid, "epicardium",
        "M 292 108 C 306 104 322 104 334 108 L 334 454 C 322 458 306 458 292 454 Z",
        "#E0B45A", "#8F6A1E", (312, 236), z_index=16, layer=layer, side="midline", stroke_width=1.7,
    ))
    # Coronary artery & vein cross-sections in subepicardial fat
    ctx.append(_ctx(
        f"ctx_subepicardial_vessels_{pid}",
        _oval(311, 294, 7.5, 7.5),
        fill_hex="#D92B3A", stroke_hex="#7A111A", stroke_width=1.5, opacity=0.92, above=True,
    ))
    ctx.append(_ctx(
        f"ctx_subepicardial_vein_{pid}",
        _oval(314, 322, 8.5, 7.5),
        fill_hex="#2F68B5", stroke_hex="#153563", stroke_width=1.5, opacity=0.92, above=True,
    ))

    # 3. Myocardium (Thickest middle layer — braided striated cardiac muscle)
    els.append(_el(
        pid, "myocardium",
        "M 334 108 C 362 102 396 104 422 110 L 422 452 C 396 458 362 460 334 454 Z",
        "#B93A49", "#631822", (378, 280), z_index=18, layer=layer, side="midline", stroke_width=1.8,
    ))

    # 4. Endocardium (Smooth inner endothelial membrane draping over inner trabeculae)
    els.append(_el(
        pid, "endocardium",
        "M 422 110 L 440 114 C 446 146 436 176 446 208 C 456 238 438 268 446 300 "
        "C 454 334 436 364 446 396 C 452 422 444 440 438 450 L 422 452 Z",
        "#F0B7C0", "#8F3D4D", (432, 250), z_index=22, layer=layer, side="midline", stroke_width=1.6, hit_width=14.0,
    ))

    # 5. Inner Trabeculae Carneae
    els.append(_el(
        pid, "trabeculae_carneae",
        "M 442 186 C 460 194 466 216 446 226 Z "
        "M 442 280 C 464 290 468 316 446 326 Z "
        "M 442 376 C 462 386 464 410 444 420 Z",
        "#A83544", "#5C1821", (454, 304), z_index=24, layer=layer, side="midline", stroke_width=1.4, hit_width=14.0,
    ))

    # 6. Left Ventricle Chamber Lumen
    els.append(_el(
        pid, "ventriculus_sinister",
        "M 440 114 L 478 120 L 478 444 L 438 450 C 446 432 452 408 446 390 "
        "C 438 360 454 330 446 298 C 438 266 456 238 446 206 C 436 176 446 144 440 114 Z",
        "#6E1D2C", "#3D0D16", (464, 166), z_index=12, layer=layer, side="left", stroke_width=1.4,
    ))

    # Foreground histological texture: collagen bundles, parietal lamina divider, braided myocytes
    ctx.append(_ctx(
        f"ctx_wall_textures_{pid}",
        "M 244 120 C 248 200 242 320 246 442 M 258 118 C 262 210 254 330 258 444 "
        "M 271 108 L 271 454 "
        "M 342 134 C 364 146 392 154 414 142 M 342 156 C 368 164 396 168 414 162 "
        "M 342 184 C 368 196 396 202 414 188 M 342 210 C 364 218 392 222 414 214 "
        "M 342 238 C 364 250 392 256 414 242 M 342 272 C 368 284 396 288 414 274 "
        "M 342 302 C 364 312 392 316 414 306 M 342 334 C 364 348 392 352 414 338 "
        "M 342 372 C 368 384 396 388 414 374 M 342 412 C 364 424 392 428 414 416",
        fill_hex=None, stroke_hex="#FFFFFF", stroke_width=1.2, opacity=0.24, above=True,
    ))
    return ctx, els


# ---------------------------------------------------------------------------
# VIEW 5: Cardiac Electrical Conduction System
# ---------------------------------------------------------------------------

def _build_heart_conduction() -> Tuple[List[Dict], List[Dict]]:
    pid = "organs_heart_conduction"
    layer = "internal"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Full anatomical great vessel silhouettes (SVC + IVC + 3-branch Aortic Arch + Pulmonary Trunk)
    ctx.append(_ctx(
        f"ctx_cond_svc_{pid}",
        "M 134 68 L 176 68 L 180 214 L 140 220 Z M 136 382 L 174 384 L 170 456 L 130 456 Z",
        fill_hex="#3B5C85", stroke_hex="#6488B5", stroke_width=1.4, opacity=0.45,
    ))
    ctx.append(_ctx(
        f"ctx_cond_aorta_{pid}",
        ANT_AORTIC_ARCH_PATH + " M 214 228 L 214 120 L 258 120 L 258 228 Z",
        fill_hex="#9E303C", stroke_hex="#C95965", stroke_width=1.4, opacity=0.42,
    ))
    ctx.append(_ctx(
        f"ctx_cond_pulm_{pid}",
        "M 212 246 C 218 194 236 154 274 148 L 352 156 L 348 182 L 274 180 C 258 202 250 228 248 248 Z",
        fill_hex="#4A6D9C", stroke_hex="#7395C4", stroke_width=1.3, opacity=0.42,
    ))

    els.append(_el(
        pid, "cor", ANT_HEART_OUTLINE,
        "#6B2632", "#9E4654", (150, 444), z_index=2, layer=layer, side="midline", stroke_width=1.7,
    ))
    els.append(_el(
        pid, "atrium_dextrum",
        "M 142 216 C 118 232 112 268 118 308 C 122 336 138 356 164 360 "
        "C 188 356 204 334 210 302 C 214 270 206 236 186 218 Z",
        "#4A2D4A", "#7A4F7A", (154, 294), z_index=8, layer=layer, side="right", stroke_width=1.3,
    ))
    els.append(_el(
        pid, "atrium_sinistrum",
        "M 278 214 C 304 206 336 212 352 232 C 362 254 358 286 344 304 "
        "C 324 312 294 312 276 300 C 266 276 266 238 278 214 Z",
        "#5E2736", "#8F4758", (318, 256), z_index=8, layer=layer, side="left", stroke_width=1.3,
    ))
    els.append(_el(
        pid, "ventriculus_dexter",
        "M 164 344 C 194 334 222 310 230 278 C 242 296 248 334 256 376 "
        "C 262 406 272 432 282 448 C 244 446 196 426 162 396 C 148 380 150 356 164 344 Z",
        "#4D2940", "#7D496A", (200, 396), z_index=8, layer=layer, side="right", stroke_width=1.3,
    ))
    els.append(_el(
        pid, "ventriculus_sinister",
        "M 278 308 C 304 306 332 308 346 322 C 354 356 352 404 340 444 "
        "C 332 458 320 464 310 456 C 296 422 284 374 276 332 Z",
        "#5E2231", "#8F4253", (320, 368), z_index=8, layer=layer, side="left", stroke_width=1.3,
    ))
    els.append(_el(
        pid, "septum_interventriculare",
        "M 238 304 C 254 300 268 302 278 310 C 284 358 296 410 314 456 "
        "C 304 464 290 464 280 454 C 266 418 252 366 238 304 Z",
        "#7D3240", "#A85260", (272, 392), z_index=10, layer=layer, side="midline", stroke_width=1.3,
    ))

    # Subtle golden pacemaker glow rings + internodal & Bachmann tracts
    ctx.append(_ctx(
        f"ctx_node_glow_{pid}",
        _oval(152, 234, 22, 22) + " " + _oval(218, 302, 20, 20),
        fill_hex="#FACC15", stroke_hex=None, stroke_width=0.5, opacity=0.18, above=True,
    ))
    ctx.append(_ctx(
        f"ctx_internodal_tracts_{pid}",
        "M 150 236 C 174 240 202 262 214 296 "
        "M 148 242 C 154 274 176 294 210 302 "
        "M 144 244 C 132 284 156 322 210 308 "
        "M 156 232 C 204 222 254 224 302 238",
        fill_hex=None, stroke_hex="#F5C42F", stroke_width=2.0, opacity=0.68, above=True,
    ))

    # 5 Selectable Conduction Structures
    els.append(_el(
        pid, "nodus_sinuatrialis",
        "M 138 232 C 140 220 154 216 162 224 C 170 232 166 248 156 250 "
        "C 144 252 136 244 138 232 Z",
        "#FACC15", "#FFF7B2", (152, 234), z_index=36, layer=layer, side="right", stroke_width=2.0, hit_width=16.0,
    ))
    els.append(_el(
        pid, "nodus_atrioventricularis",
        "M 206 300 C 208 288 222 286 230 294 C 236 302 232 316 222 318 "
        "C 210 320 204 310 206 300 Z",
        "#F59E0B", "#FEF08A", (218, 302), z_index=36, layer=layer, side="midline", stroke_width=2.0, hit_width=16.0,
    ))
    els.append(_el(
        pid, "fasciculus_atrioventricularis",
        "M 228 308 C 242 312 252 320 258 338",
        None, "#FBBF24", (246, 320), z_index=35, layer=layer, side="midline",
        kind="nerve_stroke", stroke_width=5.2, hit_width=18.0,
    ))
    els.append(_el(
        pid, "crura_fasciculi_atrioventricularis",
        "M 258 338 C 262 372 270 408 282 444 "
        "M 258 338 C 272 356 286 392 304 446 "
        "M 268 362 C 282 376 296 402 312 436",
        None, "#F5B800", (278, 394), z_index=34, layer=layer, side="midline",
        kind="nerve_stroke", stroke_width=3.8, hit_width=18.0,
    ))
    els.append(_el(
        pid, "rami_subendocardiales",
        "M 282 444 C 248 446 206 432 174 404 C 156 388 150 368 154 348 "
        "M 244 442 L 234 426 M 222 434 L 210 416 M 196 420 L 188 402 M 174 404 L 174 384 M 156 376 L 166 362 "
        "M 304 446 C 324 464 344 456 352 426 C 362 386 358 344 348 312 "
        "M 336 452 L 326 432 M 350 424 L 334 410 M 358 394 L 340 386 M 358 366 L 340 358 M 354 338 L 338 332",
        None, "#FDE047", (355, 396), z_index=33, layer=layer, side="midline",
        kind="nerve_stroke", stroke_width=2.7, hit_width=18.0,
    ))
    return ctx, els


# ---------------------------------------------------------------------------
# VIEW 6: Coronary Circulation (Used for BOTH organs_heart_coronary & arteries_coronary)
# ---------------------------------------------------------------------------

def _build_heart_coronary(plate_id: str) -> Tuple[List[Dict], List[Dict]]:
    pid = plate_id
    layer = "superficial"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx(
        f"ctx_coronary_heart_{pid}",
        ANT_HEART_OUTLINE,
        fill_hex="#8C2C38", stroke_hex="#C45C69", stroke_width=1.8, opacity=0.34,
    ))
    ctx.append(_ctx(
        f"ctx_coronary_ivc_{pid}",
        "M 134 382 L 174 384 L 170 456 L 130 456 Z",
        fill_hex="#3A5F8A", stroke_hex="#6488B5", stroke_width=1.3, opacity=0.45,
    ))
    ctx.append(_ctx(
        f"ctx_coronary_sulci_{pid}",
        "M 196 264 C 184 306 168 354 152 396 "
        "M 272 260 C 282 318 296 386 318 464",
        fill_hex=None, stroke_hex="#C7A254", stroke_width=4.0, opacity=0.22,
    ))

    # Full anatomical great vessel landmarks (SVC, 3-branch Aortic Arch, Pulmonary Trunk)
    els.append(_el(
        pid, "v_cava_superior",
        "M 140 70 C 154 64 176 66 186 74 C 188 122 190 172 192 214 L 146 220 C 144 172 142 120 140 70 Z",
        "#3E6391", "#203B5E", (166, 144), z_index=8, layer=layer, side="midline", stroke_width=1.5,
    ))
    els.append(_el(
        pid, "aorta_ascendens",
        "M 206 226 C 204 188 206 150 214 118 L 258 116 C 252 150 252 186 256 222 Z",
        "#B5333E", "#63161D", (232, 168), z_index=10, layer=layer, side="midline", stroke_width=1.6,
    ))
    els.append(_el(
        pid, "arcus_aortae", ANT_AORTIC_ARCH_PATH,
        "#C43944", "#6B1820", (276, 84), z_index=11, layer=layer, side="midline", stroke_width=1.6,
    ))
    els.append(_el(
        pid, "truncus_pulmonalis",
        "M 218 248 C 222 214 232 182 250 154 C 266 144 286 146 300 156 "
        "C 298 172 292 186 282 196 C 270 210 264 230 264 250 Z",
        "#4E73A6", "#233C5E", (258, 198), z_index=12, layer=layer, side="midline", stroke_width=1.5,
    ))

    # Cardiac Venous System (Cobalt Blue — posterior sinus subtly deeper for 3D depth)
    els.append(_el(
        pid, "sinus_coronarius",
        "M 344 294 C 312 312 268 326 222 332 C 214 328 214 316 222 312 "
        "C 264 306 304 294 334 278 C 344 278 348 288 344 294 Z",
        "#25528F", "#122B4F", (278, 312), z_index=18, layer=layer, side="midline", stroke_width=1.4, hit_width=14.0,
    ))
    els.append(_el(
        pid, "v_cardiaca_magna",
        "M 326 456 C 308 386 294 318 286 266 C 314 264 344 272 364 292 C 362 302 354 304 342 296",
        None, "#3E82DE", (312, 348), z_index=24, layer=layer, side="left",
        kind="vessel_stroke", stroke_width=3.2, hit_width=16.0,
    ))
    els.append(_el(
        pid, "v_cardiaca_media",
        "M 278 474 C 264 434 248 390 236 334",
        None, "#2B60AB", (254, 414), z_index=20, layer=layer, side="midline",
        kind="vessel_stroke", stroke_width=2.6, hit_width=16.0,
    ))

    # Coronary Arterial Tree
    els.append(_el(
        pid, "a_coronaria_sinistra",
        "M 252 224 C 264 236 274 246 280 258",
        None, "#EF233C", (268, 240), z_index=32, layer=layer, side="left",
        kind="vessel_stroke", stroke_width=4.4, hit_width=18.0,
    ))
    els.append(_el(
        pid, "ramus_interventricularis_anterior",
        "M 280 258 C 288 312 300 376 318 448 C 322 464 328 478 336 488 "
        "M 288 314 C 312 332 332 352 348 374 "
        "M 298 364 C 320 384 338 402 352 424 "
        "M 292 342 C 276 356 264 370 254 384",
        None, "#F2263E", (306, 384), z_index=34, layer=layer, side="left",
        kind="vessel_stroke", stroke_width=3.5, hit_width=18.0,
    ))
    els.append(_el(
        pid, "ramus_circumflexus",
        "M 280 258 C 312 256 346 266 372 288 C 382 298 386 314 382 336 "
        "M 352 276 C 364 308 370 342 368 376",
        None, "#E3243B", (352, 274), z_index=33, layer=layer, side="left",
        kind="vessel_stroke", stroke_width=3.2, hit_width=18.0,
    ))
    els.append(_el(
        pid, "a_coronaria_dextra",
        "M 210 228 C 190 248 172 284 160 326 C 150 360 148 388 164 416 C 180 434 202 442 222 440 "
        "M 188 254 C 174 242 164 232 156 222",
        None, "#EF233C", (162, 314), z_index=32, layer=layer, side="right",
        kind="vessel_stroke", stroke_width=3.8, hit_width=18.0,
    ))
    els.append(_el(
        pid, "ramus_marginalis_dexter",
        "M 156 374 C 184 398 214 416 248 432 C 264 438 276 444 288 450",
        None, "#E6273E", (214, 412), z_index=33, layer=layer, side="right",
        kind="vessel_stroke", stroke_width=3.0, hit_width=18.0,
    ))
    els.append(_el(
        pid, "ramus_interventricularis_posterior",
        "M 222 440 C 242 454 264 468 292 480",
        None, "#CC1F35", (254, 464), z_index=30, layer=layer, side="midline",
        kind="vessel_stroke", stroke_width=3.0, hit_width=18.0,
    ))

    # Vessel orifices
    ctx.append(_ctx(
        f"ctx_coronary_orifices_{pid}",
        _oval(247, 34, 11, 4.0) + " " + _oval(287, 32, 8.2, 3.5) + " " + _oval(325, 42, 8.2, 3.5),
        fill_hex="#69121B", stroke_hex="#E86D78", stroke_width=1.0, opacity=0.88, above=True,
    ))
    ctx.append(_ctx(
        f"ctx_coronary_svc_orifice_{pid}",
        _oval(163, 70, 21, 4.8),
        fill_hex="#182F4D", stroke_hex="#7BA1CF", stroke_width=1.0, opacity=0.85, above=True,
    ))

    return ctx, els


def build_heart_plate_data(plate_id: str) -> Tuple[List[Dict], List[Dict]]:
    """Return (context_paths, elements) for any of the 6 Heart views or arteries_coronary."""
    if plate_id == "organs_heart_anterior":
        return _build_heart_anterior()
    if plate_id == "organs_heart_posterior":
        return _build_heart_posterior()
    if plate_id == "organs_heart_section":
        return _build_heart_section()
    if plate_id == "organs_heart_wall_layers":
        return _build_heart_wall_layers()
    if plate_id == "organs_heart_conduction":
        return _build_heart_conduction()
    if plate_id in ("organs_heart_coronary", "arteries_coronary"):
        return _build_heart_coronary(plate_id)
    raise ValueError(f"Unknown heart plate_id: {plate_id}")
