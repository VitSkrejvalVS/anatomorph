import Foundation

public enum EducationalDomain: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case anatomy
    case microbiology

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .anatomy: return "Anatomie"
        case .microbiology: return "Mikrosvět"
        }
    }

    public var subtitleCs: String {
        switch self {
        case .anatomy: return "Lidské tělo a soustavy"
        case .microbiology: return "Buňky, mikroorganismy, tkáně a molekuly"
        }
    }

    public var sfSymbol: String {
        switch self {
        case .anatomy: return "figure.stand"
        case .microbiology: return "circle.hexagongrid.fill"
        }
    }
}

public enum AnatomicalModuleID: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    // Anatomie (9 modules — preserved raw values + Klouby a vazy)
    case skeletal
    case joints
    case organs
    case arteries
    case brain
    case muscles
    case nerves
    case veins
    case lymphatic

    // Mikrosvět (8 new modules — Update 2.0)
    case cellBiology = "cell_biology"
    case bacteriology
    case virology
    case mycology
    case parasitology
    case immunology
    case histology
    case molecularBiology = "molecular_biology"

    public var id: String { rawValue }

    public var domain: EducationalDomain {
        switch self {
        case .skeletal, .joints, .organs, .arteries, .brain, .muscles, .nerves, .veins, .lymphatic:
            return .anatomy
        case .cellBiology, .bacteriology, .virology, .mycology, .parasitology, .immunology, .histology, .molecularBiology:
            return .microbiology
        }
    }

    public static var anatomyModules: [AnatomicalModuleID] {
        [.skeletal, .joints, .organs, .arteries, .brain, .muscles, .nerves, .veins, .lymphatic]
    }

    public static var mikrosvetModules: [AnatomicalModuleID] {
        [.cellBiology, .bacteriology, .virology, .mycology, .parasitology, .immunology, .histology, .molecularBiology]
    }

    public static func modules(for domain: EducationalDomain) -> [AnatomicalModuleID] {
        domain == .anatomy ? anatomyModules : mikrosvetModules
    }

    public var czechName: String {
        switch self {
        case .skeletal: return "Kosterní soustava"
        case .joints: return "Klouby a vazy"
        case .organs: return "Vnitřní orgány"
        case .arteries: return "Tepenná soustava"
        case .brain: return "Mozek"
        case .muscles: return "Svalová soustava"
        case .nerves: return "Nervová soustava"
        case .veins: return "Žilní soustava"
        case .lymphatic: return "Lymfatická soustava"
        case .cellBiology: return "Buněčná biologie"
        case .bacteriology: return "Bakteriologie"
        case .virology: return "Virologie"
        case .mycology: return "Mykologie"
        case .parasitology: return "Parazitologie"
        case .immunology: return "Imunologie"
        case .histology: return "Histologie"
        case .molecularBiology: return "Molekulární biologie"
        }
    }

    public var latinName: String {
        switch self {
        case .skeletal: return "Systema skeletale"
        case .joints: return "Systema articulare"
        case .organs: return "Viscera"
        case .arteries: return "Systema arteriosum"
        case .brain: return "Encephalon"
        case .muscles: return "Systema musculare"
        case .nerves: return "Systema nervosum"
        case .veins: return "Systema venosum"
        case .lymphatic: return "Systema lymphoideum"
        case .cellBiology: return "Biologia cellularis"
        case .bacteriology: return "Bacteriologia"
        case .virology: return "Virologia"
        case .mycology: return "Mycologia"
        case .parasitology: return "Parasitologia"
        case .immunology: return "Immunologia"
        case .histology: return "Histologia"
        case .molecularBiology: return "Biologia molecularis"
        }
    }

    public var promptNounAccusative: String {
        switch self {
        case .skeletal: return "kost"
        case .joints: return "kloub nebo vaz"
        case .organs: return "orgán"
        case .arteries: return "tepnu"
        case .brain: return "strukturu mozku"
        case .muscles: return "sval"
        case .nerves: return "nerv"
        case .veins: return "žílu"
        case .lymphatic: return "lymfatickou strukturu"
        case .cellBiology: return "buněčnou strukturu"
        case .bacteriology: return "bakteriální strukturu"
        case .virology: return "virovou strukturu"
        case .mycology: return "strukturu hub"
        case .parasitology: return "parazitární strukturu"
        case .immunology: return "imunitní strukturu"
        case .histology: return "tkáňovou strukturu"
        case .molecularBiology: return "molekulární strukturu"
        }
    }

    public var sfSymbol: String {
        switch self {
        case .skeletal: return "figure.stand"
        case .joints: return "link.circle.fill"
        case .organs: return "lungs.fill"
        case .arteries: return "heart.fill"
        case .brain: return "brain.head.profile"
        case .muscles: return "figure.strengthtraining.traditional"
        case .nerves: return "bolt.fill"
        case .veins: return "drop.fill"
        case .lymphatic: return "leaf.fill"
        case .cellBiology: return "circle.circle.fill"
        case .bacteriology: return "capsule.fill"
        case .virology: return "allergens"
        case .mycology: return "sparkles"
        case .parasitology: return "ant.fill"
        case .immunology: return "shield.lefthalf.filled"
        case .histology: return "square.grid.3x3.topleft.filled"
        case .molecularBiology: return "atom"
        }
    }

    /// Module identity accent hex (Section 19 palette — never used to indicate answer correctness)
    public var accentHex: String {
        switch self {
        case .skeletal: return "#D4C5A9"
        case .joints: return "#2A8C8C"          // Clinical articular teal
        case .organs: return "#8E2944"
        case .arteries: return "#C62828"
        case .brain: return "#6E44A8"
        case .muscles: return "#B8533B"
        case .nerves: return "#C99700"
        case .veins: return "#1F5EA8"
        case .lymphatic: return "#2E7D56"
        case .cellBiology: return "#0D9488"     // Teal
        case .bacteriology: return "#658332"    // Olive green
        case .virology: return "#7C3AED"        // Purple
        case .mycology: return "#9A5B25"        // Warm brown
        case .parasitology: return "#D97706"    // Amber
        case .immunology: return "#2563EB"      // Blue
        case .histology: return "#BE185D"       // Rose
        case .molecularBiology: return "#4338CA" // Indigo
        }
    }

    public var targetStructureCount: Int {
        switch self {
        case .skeletal: return 100
        case .joints: return 45
        case .organs: return 40
        case .arteries: return 60
        case .brain: return 40
        case .muscles: return 80
        case .nerves: return 50
        case .veins: return 50
        case .lymphatic: return 30
        case .cellBiology: return 30
        case .bacteriology: return 60
        case .virology: return 45
        case .mycology: return 30
        case .parasitology: return 40
        case .immunology: return 35
        case .histology: return 50
        case .molecularBiology: return 35
        }
    }

    /// Supported quiz question mechanisms for this module.
    public var supportedQuestionTypes: [QuizQuestionType] {
        switch domain {
        case .anatomy:
            return [.identifyStructure, .matchFunction]
        case .microbiology:
            switch self {
            case .cellBiology:
                return [.identifyStructure, .recognizeStructure, .matchFunction, .orderProcess]
            case .bacteriology:
                return [.identifyStructure, .recognizeStructure, .matchFunction]
            case .virology:
                return [.identifyStructure, .recognizeStructure, .matchFunction, .orderProcess]
            case .mycology:
                return [.identifyStructure, .recognizeStructure, .matchFunction, .orderProcess]
            case .parasitology:
                return [.identifyStructure, .recognizeStructure, .matchFunction, .orderProcess]
            case .immunology:
                return [.identifyStructure, .recognizeStructure, .matchFunction, .orderProcess]
            case .histology:
                return [.identifyStructure, .recognizeStructure, .matchFunction]
            case .molecularBiology:
                return [.identifyStructure, .recognizeStructure, .matchFunction, .orderProcess]
            default:
                return [.identifyStructure]
            }
        }
    }
}

public enum LearningItemType: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case anatomicalStructure = "anatomical_structure"
    case cellularStructure = "cellular_structure"
    case organelle
    case cellType = "cell_type"
    case organism
    case virus
    case tissue
    case molecularStructure = "molecular_structure"
    case biologicalProcess = "biological_process"
    case developmentalStage = "developmental_stage"
    case biologicalConcept = "biological_concept"

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .anatomicalStructure: return "Anatomická struktura"
        case .cellularStructure: return "Buněčná struktura"
        case .organelle: return "Organela"
        case .cellType: return "Typ buňky"
        case .organism: return "Organismus"
        case .virus: return "Virus"
        case .tissue: return "Tkáň"
        case .molecularStructure: return "Molekulární struktura"
        case .biologicalProcess: return "Biologický proces"
        case .developmentalStage: return "Vývojové stadium"
        case .biologicalConcept: return "Biologický pojem"
        }
    }

    public var shortBadgeCs: String {
        switch self {
        case .anatomicalStructure: return "Anatomie"
        case .cellularStructure: return "Buňka"
        case .organelle: return "Organela"
        case .cellType: return "Typ buňky"
        case .organism: return "Organismus"
        case .virus: return "Virus"
        case .tissue: return "Tkáň"
        case .molecularStructure: return "Molekula"
        case .biologicalProcess: return "Proces"
        case .developmentalStage: return "Stadium"
        case .biologicalConcept: return "Pojem"
        }
    }
}

public enum BiologicalScaleCategory: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case organ
    case tissue
    case cell
    case organelle
    case molecule
    case microorganism

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .organ: return "Orgán"
        case .tissue: return "Tkáň"
        case .cell: return "Buňka"
        case .organelle: return "Organela"
        case .molecule: return "Molekula"
        case .microorganism: return "Mikroorganismus"
        }
    }

    public var orderIndex: Int {
        switch self {
        case .organ: return 0
        case .tissue: return 1
        case .cell: return 2
        case .organelle: return 3
        case .molecule: return 4
        case .microorganism: return 2
        }
    }
}

public enum QuizQuestionType: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case identifyStructure = "identify_structure"
    case recognizeStructure = "recognize_structure"
    case orderProcess = "order_process"
    case matchFunction = "match_function"

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .identifyStructure: return "Identifikace struktury"
        case .recognizeStructure: return "Rozpoznávání"
        case .orderProcess: return "Řazení procesů"
        case .matchFunction: return "Přiřazování funkcí"
        }
    }

    public var shortLabelCs: String {
        switch self {
        case .identifyStructure: return "Identifikace"
        case .recognizeStructure: return "Rozpoznávání"
        case .orderProcess: return "Řazení"
        case .matchFunction: return "Funkce"
        }
    }

    public var sfSymbol: String {
        switch self {
        case .identifyStructure: return "hand.tap"
        case .recognizeStructure: return "checklist"
        case .orderProcess: return "arrow.up.arrow.down"
        case .matchFunction: return "gearshape.2"
        }
    }
}

public enum BiologicalRelationType: String, Codable, CaseIterable, Sendable, Hashable {
    case partOf = "part_of"
    case contains
    case foundIn = "found_in"
    case performsFunction = "performs_function"
    case associatedWith = "associated_with"
    case developmentalStageOf = "developmental_stage_of"
    case participatesInProcess = "participates_in_process"
    case nextStage = "next_stage"
    case relatedStructure = "related_structure"

    public var czechLabel: String {
        switch self {
        case .partOf: return "Součást"
        case .contains: return "Obsahuje"
        case .foundIn: return "Výskyt v"
        case .performsFunction: return "Zajišťuje funkci"
        case .associatedWith: return "Souvisí s"
        case .developmentalStageOf: return "Vývojové stadium"
        case .participatesInProcess: return "Účast v procesu"
        case .nextStage: return "Následující fáze"
        case .relatedStructure: return "Související struktura"
        }
    }
}

public enum AnatomicalRegionID: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case wholeBody = "whole_body"
    case headNeck = "head_neck"
    case thorax = "thorax"
    case abdomen = "abdomen"
    case pelvis = "pelvis"
    case spine = "spine"
    case upperLimb = "upper_limb"
    case lowerLimb = "lower_limb"
    case hand = "hand"
    case foot = "foot"
    // Microscopic regions (Update 2.0)
    case cellular = "cellular"
    case microbial = "microbial"
    case histological = "histological"
    case molecular = "molecular"

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .wholeBody: return "Celé tělo"
        case .headNeck: return "Hlava a krk"
        case .thorax: return "Hrudník"
        case .abdomen: return "Břicho"
        case .pelvis: return "Pánev"
        case .spine: return "Páteř"
        case .upperLimb: return "Horní končetiny"
        case .lowerLimb: return "Dolní končetiny"
        case .hand: return "Ruka"
        case .foot: return "Chodidlo"
        case .cellular: return "Buněčná úroveň"
        case .microbial: return "Mikroorganismy"
        case .histological: return "Histologický preparát"
        case .molecular: return "Molekulární úroveň"
        }
    }

    public static var anatomyRegions: [AnatomicalRegionID] {
        [.wholeBody, .headNeck, .thorax, .abdomen, .pelvis, .spine, .upperLimb, .lowerLimb, .hand, .foot]
    }
}

public enum AnatomicalPerspective: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case anterior
    case posterior
    case lateralLeft = "lateral_left"
    case lateralRight = "lateral_right"
    case superior
    case inferior
    case sagittalSection = "sagittal_section"
    case coronalSection = "coronal_section"
    case horizontalSection = "horizontal_section"
    case crossSection = "cross_section"
    case microscopy
    case diagram

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .anterior: return "Zepředu"
        case .posterior: return "Zezadu"
        case .lateralLeft: return "Z levého boku"
        case .lateralRight: return "Z pravého boku"
        case .superior: return "Shora"
        case .inferior: return "Zdola"
        case .sagittalSection: return "Sagittální řez"
        case .coronalSection: return "Frontální řez"
        case .horizontalSection: return "Příčný řez"
        case .crossSection: return "Příčný řez"
        case .microscopy: return "Mikroskopický snímek"
        case .diagram: return "Schéma"
        }
    }

    public var latinName: String {
        switch self {
        case .anterior: return "Anterior"
        case .posterior: return "Posterior"
        case .lateralLeft: return "Lateralis sinister"
        case .lateralRight: return "Lateralis dexter"
        case .superior: return "Superior"
        case .inferior: return "Inferior"
        case .sagittalSection: return "Sectio sagittalis"
        case .coronalSection: return "Sectio frontalis"
        case .horizontalSection: return "Sectio transversalis"
        case .crossSection: return "Sectio transversalis"
        case .microscopy: return "Microscopia"
        case .diagram: return "Schema"
        }
    }

    public var shortLabel: String {
        switch self {
        case .anterior: return "Zepředu"
        case .posterior: return "Zezadu"
        case .lateralLeft: return "Levý bok"
        case .lateralRight: return "Pravý bok"
        case .superior: return "Shora"
        case .inferior: return "Zdola"
        case .sagittalSection: return "Sagittální"
        case .coronalSection: return "Frontální"
        case .horizontalSection: return "Příčný"
        case .crossSection: return "Řez"
        case .microscopy: return "Mikroskop"
        case .diagram: return "Schéma"
        }
    }
}

public enum AnatomicalLayer: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case superficial
    case deep
    case external
    case `internal`

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .superficial: return "Povrchová vrstva"
        case .deep: return "Hluboká vrstva"
        case .external: return "Vnější pohled"
        case .internal: return "Vnitřní řez"
        }
    }
}

public enum AnatomicalSexVariant: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case neutral
    case male
    case female

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .neutral: return "Obecný"
        case .male: return "Muž"
        case .female: return "Žena"
        }
    }
}

public enum AnatomicalDifficulty: String, Codable, CaseIterable, Identifiable, Sendable, Hashable, Comparable {
    case easy
    case medium
    case hard

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .easy: return "Lehká"
        case .medium: return "Střední"
        case .hard: return "Těžká"
        }
    }

    private var rankOrder: Int {
        switch self {
        case .easy: return 0
        case .medium: return 1
        case .hard: return 2
        }
    }

    public static func < (lhs: AnatomicalDifficulty, rhs: AnatomicalDifficulty) -> Bool {
        lhs.rankOrder < rhs.rankOrder
    }
}

public enum DifficultyFilter: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case all
    case easy
    case medium
    case hard

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .all: return "Vše"
        case .easy: return "Lehká"
        case .medium: return "Střední"
        case .hard: return "Těžká"
        }
    }

    public func matches(_ difficulty: AnatomicalDifficulty) -> Bool {
        switch self {
        case .all: return true
        case .easy: return difficulty == .easy
        case .medium: return difficulty == .medium
        case .hard: return difficulty == .hard
        }
    }
}

public enum AnatomicalLaterality: String, Codable, Sendable, Hashable {
    case unpaired
    case bilateral
    case leftOnly = "left_only"
    case rightOnly = "right_only"
}

public enum AnatomicalSide: String, Codable, Sendable, Hashable {
    case left
    case right
    case midline

    public var czechAdjectivePrefix: String {
        switch self {
        case .left: return "Levá/Levý"
        case .right: return "Pravá/Pravý"
        case .midline: return ""
        }
    }

    public var czechShort: String {
        switch self {
        case .left: return "vlevo"
        case .right: return "vpravo"
        case .midline: return "střední rovina"
        }
    }

    public var latinAdjective: String {
        switch self {
        case .left: return "sinister"
        case .right: return "dexter"
        case .midline: return ""
        }
    }
}
