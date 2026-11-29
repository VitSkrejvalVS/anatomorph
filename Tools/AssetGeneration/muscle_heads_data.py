#!/usr/bin/env python3
"""Anatomically accurate multi-head / multi-part muscle breakdowns (TA2 & Čihák)
for display in Anatomorf's information panels."""

from typing import Dict, List

MUSCLE_HEADS_BY_ID: Dict[str, List[Dict[str, str]]] = {
    "m_biceps_brachii": [
        {
            "nameCs": "Dlouhá hlava",
            "nameLa": "Caput longum",
            "originCs": "Začíná na tuberculum supraglenoidale lopatky; šlacha prochází ramenním kloubem a mezihrbolkovým žlábkem pažní kosti.",
        },
        {
            "nameCs": "Krátká hlava",
            "nameLa": "Caput breve",
            "originCs": "Začíná na hákovém výběžku lopatky (processus coracoideus scapulae) společně s m. coracobrachialis.",
        },
    ],
    "m_triceps_brachii": [
        {
            "nameCs": "Dlouhá hlava",
            "nameLa": "Caput longum",
            "originCs": "Začíná na tuberculum infraglenoidale lopatky (jediná dvoukloubová hlava tricepsu).",
        },
        {
            "nameCs": "Zevní hlava",
            "nameLa": "Caput laterale",
            "originCs": "Začíná na zadní ploše pažní kosti nad rýhou vřetenního nervu (sulcus nervi radialis).",
        },
        {
            "nameCs": "Vnitřní hlava",
            "nameLa": "Caput mediale",
            "originCs": "Začíná na zadní ploše pažní kosti pod sulcus nervi radialis a na mezisvalových přepážkách.",
        },
    ],
    "m_quadriceps_femoris": [
        {
            "nameCs": "Přímý sval stehenní",
            "nameLa": "Musculus rectus femoris",
            "originCs": "Dvoukloubová hlava: caput rectum ze spina iliaca anterior inferior a caput reflexum nad acetabulem.",
        },
        {
            "nameCs": "Zevní široký sval stehenní",
            "nameLa": "Musculus vastus lateralis",
            "originCs": "Začíná na velkém chocholíku (trochanter major) a labium laterale lineae asperae femuru.",
        },
        {
            "nameCs": "Vnitřní široký sval stehenní",
            "nameLa": "Musculus vastus medialis",
            "originCs": "Začíná na linea intertrochanterica a labium mediale lineae asperae; stabilizuje čéšku mediálně.",
        },
        {
            "nameCs": "Střední široký sval stehenní",
            "nameLa": "Musculus vastus intermedius",
            "originCs": "Leží hluboko pod m. rectus femoris na přední a zevní ploše těla stehenní kosti.",
        },
    ],
    "m_rectus_femoris": [
        {
            "nameCs": "Přímá hlava",
            "nameLa": "Caput rectum",
            "originCs": "Začíná na dolním předním trnu kyčelním (spina iliaca anterior inferior).",
        },
        {
            "nameCs": "Ohnutá hlava",
            "nameLa": "Caput reflexum",
            "originCs": "Začíná nad horním okrajem kyčelní jamky (acetabulum) a splývá s kloubním pouzdrem.",
        },
    ],
    "m_biceps_femoris": [
        {
            "nameCs": "Dlouhá hlava",
            "nameLa": "Caput longum",
            "originCs": "Začíná na sedacím hrbolu (tuber ischiadicum); dvoukloubová hlava extendující kyčel a flektující koleno.",
        },
        {
            "nameCs": "Krátká hlava",
            "nameLa": "Caput breve",
            "originCs": "Začíná na labium laterale lineae asperae stehenní kosti; jednokloubová hlava pro flexi kolene.",
        },
    ],
    "m_gastrocnemius": [
        {
            "nameCs": "Vnitřní hlava",
            "nameLa": "Caput mediale",
            "originCs": "Začíná nad vnitřním kondylem stehenní kosti (condylus medialis femoris); bývá mohutnější a dosahuje níže.",
        },
        {
            "nameCs": "Zevní hlava",
            "nameLa": "Caput laterale",
            "originCs": "Začíná na zevní ploše zevního kondylu stehenní kosti (condylus lateralis femoris).",
        },
    ],
    "m_sternocleidomastoideus": [
        {
            "nameCs": "Hrudní hlava",
            "nameLa": "Caput sternale",
            "originCs": "Začíná oblou šlachou na přední ploše rukojeti hrudní kosti (manubrium sterni).",
        },
        {
            "nameCs": "Klíční hlava",
            "nameLa": "Caput claviculare",
            "originCs": "Začíná plochým začátkem na horní ploše vnitřní třetiny klíční kosti (clavicula).",
        },
    ],
    "m_pronator_teres": [
        {
            "nameCs": "Pažní hlava",
            "nameLa": "Caput humerale",
            "originCs": "Mohutnější povrchová hlava začínající na epicondylus medialis humeri.",
        },
        {
            "nameCs": "Loketní hlava",
            "nameLa": "Caput ulnare",
            "originCs": "Hluboká hlava začínající na processus coronoideus ulnae; mezi oběma hlavami prochází n. medianus.",
        },
    ],
    "m_flexor_carpi_ulnaris": [
        {
            "nameCs": "Pažní hlava",
            "nameLa": "Caput humerale",
            "originCs": "Začíná na epicondylus medialis humeri společnou šlachou flexorů.",
        },
        {
            "nameCs": "Loketní hlava",
            "nameLa": "Caput ulnare",
            "originCs": "Začíná na okovci (olecranon) a horních dvou třetinách zadní hrany loketní kosti; mezi hlavami prochází n. ulnaris.",
        },
    ],
    "m_flexor_digitorum_superficialis": [
        {
            "nameCs": "Pažněloketní hlava",
            "nameLa": "Caput humeroulnare",
            "originCs": "Začíná na epicondylus medialis humeri a processus coronoideus loketní kosti.",
        },
        {
            "nameCs": "Vřetenní hlava",
            "nameLa": "Caput radiale",
            "originCs": "Začíná podél horní poloviny přední plochy těla vřetenní kosti (radius).",
        },
    ],
    "m_extensor_carpi_ulnaris": [
        {
            "nameCs": "Pažní hlava",
            "nameLa": "Caput humerale",
            "originCs": "Začíná na epicondylus lateralis humeri společnou šlachou extenzorů.",
        },
        {
            "nameCs": "Loketní hlava",
            "nameLa": "Caput ulnare",
            "originCs": "Začíná ze zadní hrany loketní kosti a hluboké předloketní povázky.",
        },
    ],
    "m_deltoideus": [
        {
            "nameCs": "Klíční část (přední hlava)",
            "nameLa": "Pars clavicularis",
            "originCs": "Začíná na zevní třetině klíční kosti; provádí flexi a vnitřní rotaci v rameni.",
        },
        {
            "nameCs": "Nadpažková část (střední hlava)",
            "nameLa": "Pars acromialis",
            "originCs": "Začíná na nadpažku (acromion) lopatky; hlavní abduktor paže.",
        },
        {
            "nameCs": "Hřebenová část (zadní hlava)",
            "nameLa": "Pars spinalis",
            "originCs": "Začíná na hřebeni lopatky (spina scapulae); provádí extenzi a zevní rotaci paže.",
        },
    ],
    "m_pectoralis_major": [
        {
            "nameCs": "Klíční část",
            "nameLa": "Pars clavicularis",
            "originCs": "Začíná na vnitřní polovině přední plochy klíční kosti.",
        },
        {
            "nameCs": "Hrudněžeberní část",
            "nameLa": "Pars sternocostalis",
            "originCs": "Nejmohutnější část začínající na přední ploše hrudní kosti a chrupavkách 1.–6. žebra.",
        },
        {
            "nameCs": "Břišní část",
            "nameLa": "Pars abdominalis",
            "originCs": "Začíná z předního listu pochvy přímého svalu břišního (vagina musculi recti abdominis).",
        },
    ],
    "m_trapezius": [
        {
            "nameCs": "Sestupná část",
            "nameLa": "Pars descendens",
            "originCs": "Od týlní kosti a šíjového vazu k zevní třetině klíční kosti; zvedá rameno a lopatku.",
        },
        {
            "nameCs": "Příčná část",
            "nameLa": "Pars transversa",
            "originCs": "Od trnových výběžků C7–Th3 k akromiu; přitahuje lopatku k páteři (retrakce).",
        },
        {
            "nameCs": "Vzestupná část",
            "nameLa": "Pars ascendens",
            "originCs": "Od trnových výběžků Th4–Th12 ke spina scapulae; stahuje lopatku dolů a rotuje ji zevně.",
        },
    ],
    "m_iliopsoas": [
        {
            "nameCs": "Velký sval bederní",
            "nameLa": "Musculus psoas major",
            "originCs": "Začíná na tělech, meziobratlových ploténkách a příčných výběžcích obratlů Th12–L5.",
        },
        {
            "nameCs": "Kyčelní sval",
            "nameLa": "Musculus iliacus",
            "originCs": "Vystýlá jámu kyčelní kosti (fossa iliaca) a společně s m. psoas se upíná na trochanter minor femuru.",
        },
    ],
    "m_erector_spinae": [
        {
            "nameCs": "Kyčelněžeberní sval",
            "nameLa": "Musculus iliocostalis",
            "originCs": "Zevní sloupec (lumborum, thoracis, cervicis) rozepjatý mezi křížovou/kyčelní kostí a žebry.",
        },
        {
            "nameCs": "Nejdelší sval",
            "nameLa": "Musculus longissimus",
            "originCs": "Střední nejmohutnější sloupec (thoracis, cervicis, capitis) k příčným výběžkům a bradavkovému výběžku.",
        },
        {
            "nameCs": "Trnový sval",
            "nameLa": "Musculus spinalis",
            "originCs": "Vnitřní sloupec (thoracis, cervicis, capitis) spojující trnové výběžky obratlů.",
        },
    ],
    "m_occipitofrontalis": [
        {
            "nameCs": "Čelní bříško",
            "nameLa": "Venter frontalis",
            "originCs": "Vychází z galea aponeurotica a vyzařuje do kůže obočí a kořene nosu.",
        },
        {
            "nameCs": "Týlní bříško",
            "nameLa": "Venter occipitalis",
            "originCs": "Začíná na linea nuchalis suprema týlní kosti a napíná galea aponeurotica dozadu.",
        },
    ],
    "m_masseter": [
        {
            "nameCs": "Povrchová část",
            "nameLa": "Pars superficialis",
            "originCs": "Začíná na předních dvou třetinách dolního okraje jařmového oblouku; táhne čelist nahoru a vpřed.",
        },
        {
            "nameCs": "Hluboká část",
            "nameLa": "Pars profunda",
            "originCs": "Začíná na zadní třetině a vnitřní ploše jařmového oblouku; svislý průběh k větvi dolní čelisti.",
        },
    ],
    "m_adductor_magnus": [
        {
            "nameCs": "Přitahovací část",
            "nameLa": "Pars adductorica",
            "originCs": "Začíná na ramenu stydké a sedací kosti a upíná se podél linea aspera (inervace n. obturatorius).",
        },
        {
            "nameCs": "Sedacěkondylární část",
            "nameLa": "Pars ischiocondylaris",
            "originCs": "Začíná na tuber ischiadicum a upíná se na tuberculum adductorium femuru (inervace n. tibialis).",
        },
    ],
    "m_orbicularis_oculi": [
        {
            "nameCs": "Očnicová část",
            "nameLa": "Pars orbitalis",
            "originCs": "Obkružuje kostěný okraj očnice; zajišťuje pevné, vědomé sevření očních víček.",
        },
        {
            "nameCs": "Víčková část",
            "nameLa": "Pars palpebralis",
            "originCs": "Probíhá v podkoží horního a dolního víčka; zajišťuje jemné reflexní mrkání.",
        },
        {
            "nameCs": "Slzná část",
            "nameLa": "Pars lacrimalis",
            "originCs": "Hluboká část za slzným váčkem; podporuje odtok slz do slzovodu.",
        },
    ],
    "m_latissimus_dorsi": [
        {
            "nameCs": "Páteřní část",
            "nameLa": "Pars vertebralis",
            "originCs": "Začíná z trnových výběžků Th7–L5 a hrudněbederní povázky (fascia thoracolumbalis).",
        },
        {
            "nameCs": "Kyčelní část",
            "nameLa": "Pars iliaca",
            "originCs": "Začíná ze zadní třetiny hřebene kosti kyčelní (crista iliaca).",
        },
        {
            "nameCs": "Žeberní část",
            "nameLa": "Pars costalis",
            "originCs": "Začíná svalovými zuby z 9.–12. žebra.",
        },
        {
            "nameCs": "Lopatková část",
            "nameLa": "Pars scapularis",
            "originCs": "Drobné snopce přibírané z dolního úhlu lopatky (angulus inferior scapulae).",
        },
    ],
    "m_serratus_anterior": [
        {
            "nameCs": "Horní část",
            "nameLa": "Pars superior",
            "originCs": "Od 1.–2. žebra k hornímu úhlu lopatky.",
        },
        {
            "nameCs": "Střední část",
            "nameLa": "Pars intermedia",
            "originCs": "Od 2.–4. žebra podél vnitřního okraje lopatky.",
        },
        {
            "nameCs": "Dolní část",
            "nameLa": "Pars inferior",
            "originCs": "Od 5.–9. žebra k dolnímu úhlu lopatky; klíčová pro zevní rotaci lopatky při vzpažení.",
        },
    ],
    "mm_scaleni": [
        {
            "nameCs": "Přední šikmý sval",
            "nameLa": "Musculus scalenus anterior",
            "originCs": "Z příčných výběžků C3–C6 k tuberculum musculi scaleni anterioris na 1. žebru.",
        },
        {
            "nameCs": "Střední šikmý sval",
            "nameLa": "Musculus scalenus medius",
            "originCs": "Z příčných výběžků C2–C7 k 1. žebru za brázdou podklíčkové tepny.",
        },
        {
            "nameCs": "Zadní šikmý sval",
            "nameLa": "Musculus scalenus posterior",
            "originCs": "Z příčných výběžků C5–C7 na zevní plochu 2. žebra.",
        },
    ],
    "diaphragma": [
        {
            "nameCs": "Hrudní část",
            "nameLa": "Pars sternalis",
            "originCs": "Začíná ze zadní plochy mečovitého výběžku hrudní kosti (processus xiphoideus).",
        },
        {
            "nameCs": "Žeberní část",
            "nameLa": "Pars costalis",
            "originCs": "Začíná z vnitřních ploch chrupavek a kostěných částí 7.–12. žebra; tvoří klenby bránice.",
        },
        {
            "nameCs": "Bederní část",
            "nameLa": "Pars lumbalis",
            "originCs": "Pravé a levé raménko (crus dextrum et sinistrum) od těl obratlů L1–L3 a vazivových oblouků.",
        },
    ],
    "thenar": [
        {
            "nameCs": "Krátký odtahovač palce",
            "nameLa": "Musculus abductor pollicis brevis",
            "originCs": "Povrchový sval palcového valu od retinaculum flexorum a loďkovité kosti.",
        },
        {
            "nameCs": "Krátký ohýbač palce (2 hlavy)",
            "nameLa": "Musculus flexor pollicis brevis (caput superficiale et profundum)",
            "originCs": "Povrchová hlava (n. medianus) z retinaculum flexorum a hluboká hlava (n. ulnaris) ze zápěstních kostí.",
        },
        {
            "nameCs": "Oponent palce",
            "nameLa": "Musculus opponens pollicis",
            "originCs": "Hlubší sval provádějící opozici palce proti ostatním prstům.",
        },
        {
            "nameCs": "Přitahovač palce (2 hlavy)",
            "nameLa": "Musculus adductor pollicis (caput obliquum et transversum)",
            "originCs": "Šikmá hlava ze zápěstí a příčná hlava z 3. záprstní kosti.",
        },
    ],
}
