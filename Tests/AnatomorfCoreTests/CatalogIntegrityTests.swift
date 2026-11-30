import AnatomorfResources
import XCTest
@testable import AnatomorfCore

final class CatalogIntegrityTests: XCTestCase {
    func testBundledCatalogLoadsAllEightModulesAndTargets() throws {
        let catalog = try AnatomyCatalogLoader.loadCatalog(from: AnatomorfResourcesBundle.bundle)
        let manifest = try AnatomyCatalogLoader.loadAssetManifest(from: AnatomorfResourcesBundle.bundle)
        let repo = IllustrationRepository(bundle: AnatomorfResourcesBundle.bundle, maxCachedPlates: 4)

        XCTAssertGreaterThanOrEqual(catalog.structures.count, 450)
        XCTAssertEqual(repo.allMetadata.count, manifest.entries.count)
        XCTAssertGreaterThanOrEqual(repo.allMetadata.count, 35)

        for mod in AnatomicalModuleID.allCases {
            let list = catalog.structuresByModule[mod] ?? []
            XCTAssertGreaterThanOrEqual(
                list.count,
                mod.targetStructureCount,
                "Module \(mod.rawValue) has \(list.count) < target \(mod.targetStructureCount)"
            )
            XCTAssertTrue(list.allSatisfy(\.isQuizEligible), "All structures in \(mod.rawValue) must be quiz eligible")
        }

        // Shared canonical structure verification (spleen in both organs and lymphatic)
        let splen = try XCTUnwrap(catalog.structure(id: "splen"))
        XCTAssertTrue(splen.modules.contains(.organs))
        XCTAssertTrue(splen.modules.contains(.lymphatic))

        // Verify every bundled illustration decodes, compiles to non-empty CGPaths, and respects LRU eviction
        for meta in repo.allMetadata {
            let compiled = try repo.loadCompiled(id: meta.id)
            XCTAssertFalse(compiled.elements.isEmpty, "Plate \(meta.id) has no elements")
            for el in compiled.elements {
                XCTAssertFalse(el.cgPath.isEmpty, "Empty CGPath on \(el.element.id)")
                XCTAssertNotNil(catalog.structure(id: el.element.structureId), "Orphan structureId \(el.element.structureId)")
            }
        }
        XCTAssertLessThanOrEqual(repo.cachedCount, 4, "LRU cache must stay bounded")
    }

    func testMultiHeadMusclesListAllAnatomicalHeads() throws {
        let catalog = try AnatomyCatalogLoader.loadCatalog(from: AnatomorfResourcesBundle.bundle)
        let expectedHeadCounts: [String: Int] = [
            "m_biceps_brachii": 2,
            "m_triceps_brachii": 3,
            "m_quadriceps_femoris": 4,
            "m_biceps_femoris": 2,
            "m_gastrocnemius": 2,
            "m_sternocleidomastoideus": 2,
            "m_deltoideus": 3,
            "m_pectoralis_major": 3,
            "m_trapezius": 3,
        ]
        for (structureId, expectedCount) in expectedHeadCounts {
            let muscle = try XCTUnwrap(catalog.structure(id: structureId), "Missing muscle \(structureId)")
            let heads = try XCTUnwrap(muscle.muscleHeads, "Expected muscleHeads on \(structureId)")
            XCTAssertEqual(heads.count, expectedCount, "\(structureId) should list \(expectedCount) heads/parts")
            for head in heads {
                XCTAssertFalse(head.nameCs.isEmpty)
                XCTAssertFalse(head.nameLa.isEmpty)
                XCTAssertFalse(head.originCs.isEmpty)
            }
        }
    }

    func testDetailedMultiViewHeartAtlasAndHitTesting() throws {
        let catalog = try AnatomyCatalogLoader.loadCatalog(from: AnatomorfResourcesBundle.bundle)
        let repo = IllustrationRepository(bundle: AnatomorfResourcesBundle.bundle, maxCachedPlates: 8)

        let heartPlateIds = [
            "organs_heart_anterior",
            "organs_heart_posterior",
            "organs_heart_section",
            "organs_heart_wall_layers",
            "organs_heart_conduction",
            "organs_heart_coronary",
            "arteries_coronary",
        ]

        for pid in heartPlateIds {
            let compiled = try repo.loadCompiled(id: pid)
            XCTAssertGreaterThanOrEqual(compiled.elements.count, 6, "Heart plate \(pid) should have rich interactive anatomy")
        }

        let requiredHeartStructures = [
            "cor", "apex_cordis", "basis_cordis",
            "atrium_dextrum", "atrium_sinistrum", "ventriculus_dexter", "ventriculus_sinister",
            "auricula_dextra", "auricula_sinistra",
            "sulcus_coronarius", "sulcus_interventricularis_anterior", "sulcus_interventricularis_posterior",
            "aorta_ascendens", "arcus_aortae", "truncus_pulmonalis",
            "a_pulmonalis_dextra", "a_pulmonalis_sinistra",
            "v_cava_superior", "v_cava_inferior", "vv_pulmonales",
            "septum_interatriale", "septum_interventriculare", "fossa_ovalis",
            "trabeculae_carneae", "musculi_papillares", "chordae_tendineae",
            "valva_tricuspidalis", "valva_mitralis", "valva_aortae", "valva_trunci_pulmonalis",
            "endocardium", "myocardium", "epicardium", "pericardium",
            "a_coronaria_dextra", "a_coronaria_sinistra",
            "ramus_interventricularis_anterior", "ramus_circumflexus",
            "v_cardiaca_magna", "v_cardiaca_media", "sinus_coronarius",
            "nodus_sinuatrialis", "nodus_atrioventricularis",
            "fasciculus_atrioventricularis", "crura_fasciculi_atrioventricularis", "rami_subendocardiales",
        ]

        for sid in requiredHeartStructures {
            let s = try XCTUnwrap(catalog.structure(id: sid), "Missing required heart structure \(sid)")
            XCTAssertTrue(s.isQuizEligible, "\(sid) must be quiz eligible")
            XCTAssertFalse(s.representations.isEmpty, "\(sid) must have visual representations")
        }

        // Verify key internal valves & landmarks are directly tappable on the coronal cutaway
        let section = try repo.loadCompiled(id: "organs_heart_section")
        for targetId in ["valva_tricuspidalis", "valva_mitralis", "valva_aortae", "valva_trunci_pulmonalis", "fossa_ovalis", "septum_interventriculare"] {
            let el = try XCTUnwrap(section.elementsByStructureId[targetId]?.first, "Missing \(targetId) on organs_heart_section")
            let outcome = HitTestEngine.hitTest(
                canvasPoint: el.element.labelAnchor,
                in: section,
                activeLayer: .internal,
                zoomScale: 1.0
            )
            switch outcome {
            case .hit(let c):
                XCTAssertEqual(c.structureId, targetId, "Expected hit on \(targetId), got \(c.structureId)")
            case .ambiguous(let list):
                XCTAssertTrue(list.contains { $0.structureId == targetId }, "Expected \(targetId) in ambiguous hits")
            case .miss:
                XCTFail("Missed \(targetId) at its own label anchor")
            }
        }

        // Verify all 4 wall layers are individually hittable on organs_heart_wall_layers
        let wallPlate = try repo.loadCompiled(id: "organs_heart_wall_layers")
        for layerId in ["pericardium", "epicardium", "myocardium", "endocardium"] {
            let el = try XCTUnwrap(wallPlate.elementsByStructureId[layerId]?.first, "Missing \(layerId) on wall layers plate")
            let outcome = HitTestEngine.hitTest(canvasPoint: el.element.labelAnchor, in: wallPlate, activeLayer: .internal)
            switch outcome {
            case .hit(let c):
                XCTAssertEqual(c.structureId, layerId)
            case .ambiguous(let list):
                XCTAssertTrue(list.contains { $0.structureId == layerId })
            case .miss:
                XCTFail("Missed \(layerId) on wall layers plate")
            }
        }

        // Verify conduction system structures are individually hittable
        let condPlate = try repo.loadCompiled(id: "organs_heart_conduction")
        for condId in ["nodus_sinuatrialis", "nodus_atrioventricularis", "fasciculus_atrioventricularis", "crura_fasciculi_atrioventricularis", "rami_subendocardiales"] {
            let el = try XCTUnwrap(condPlate.elementsByStructureId[condId]?.first, "Missing \(condId) on conduction plate")
            let outcome = HitTestEngine.hitTest(canvasPoint: el.element.labelAnchor, in: condPlate, activeLayer: .internal)
            switch outcome {
            case .hit(let c):
                XCTAssertEqual(c.structureId, condId)
            case .ambiguous(let list):
                XCTAssertTrue(list.contains { $0.structureId == condId })
            case .miss:
                XCTFail("Missed \(condId) on conduction plate")
            }
        }
    }

    func testJointsModulePlatesAndHitTesting() throws {
        let catalog = try AnatomyCatalogLoader.loadCatalog(from: AnatomorfResourcesBundle.bundle)
        let repo = IllustrationRepository(bundle: AnatomorfResourcesBundle.bundle, maxCachedPlates: 16)

        XCTAssertTrue(AnatomicalModuleID.anatomyModules.contains(.joints))
        let jointStructures = catalog.structuresByModule[.joints] ?? []
        XCTAssertGreaterThanOrEqual(jointStructures.count, AnatomicalModuleID.joints.targetStructureCount)

        let expectedJointPlates = [
            "joints_overview_anterior",
            "joints_synovial_section",
            "joints_knee_anterior",
            "joints_knee_sagittal",
            "joints_shoulder_anterior",
            "joints_shoulder_coronal",
            "joints_hip_anterior",
            "joints_hip_coronal",
            "joints_elbow_anterior",
            "joints_ankle_lateral",
            "joints_ankle_medial",
            "joints_wrist_anterior",
            "joints_spine_ligaments",
        ]
        for pid in expectedJointPlates {
            let compiled = try repo.loadCompiled(id: pid)
            XCTAssertFalse(compiled.elements.isEmpty, "Joint plate \(pid) has no elements")
            XCTAssertFalse(compiled.illustration.contextPaths.isEmpty, "Joint plate \(pid) should include bone osteology context")
        }

        // Verify major joints on full-body overview are directly hittable
        let overview = try repo.loadCompiled(id: "joints_overview_anterior")
        for targetId in ["articulatio_humeri", "articulatio_cubiti", "articulatio_coxae", "articulatio_genus", "articulatio_talocruralis"] {
            let el = try XCTUnwrap(overview.elementsByStructureId[targetId]?.first, "Missing \(targetId) on joints_overview_anterior")
            let outcome = HitTestEngine.hitTest(canvasPoint: el.element.labelAnchor, in: overview, activeLayer: .superficial)
            switch outcome {
            case .hit(let c):
                XCTAssertEqual(c.structureId, targetId)
            case .ambiguous(let list):
                XCTAssertTrue(list.contains { $0.structureId == targetId })
            case .miss:
                XCTFail("Missed \(targetId) on joints_overview_anterior")
            }
        }

        // Verify key ligaments and menisci on knee anterior plate are hittable
        let kneeAnt = try repo.loadCompiled(id: "joints_knee_anterior")
        for targetId in ["lig_cruciatum_anterius", "lig_cruciatum_posterius", "lig_collaterale_tibiale", "lig_collaterale_fibulare", "meniscus_medialis", "meniscus_lateralis"] {
            let el = try XCTUnwrap(kneeAnt.elementsByStructureId[targetId]?.first, "Missing \(targetId) on joints_knee_anterior")
            let outcome = HitTestEngine.hitTest(canvasPoint: el.element.labelAnchor, in: kneeAnt, activeLayer: .superficial)
            switch outcome {
            case .hit(let c):
                XCTAssertEqual(c.structureId, targetId)
            case .ambiguous(let list):
                XCTAssertTrue(list.contains { $0.structureId == targetId })
            case .miss:
                XCTFail("Missed \(targetId) on joints_knee_anterior")
            }
        }
    }
}
