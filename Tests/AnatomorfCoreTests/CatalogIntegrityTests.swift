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
}
