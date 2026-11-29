#!/usr/bin/env python3
"""Generates a clean, self-contained native iOS & iPadOS Xcode project (Anatomorf.xcodeproj)
with Anatomorf (app), AnatomorfCore (static library), AnatomorfResources (static library),
and AnatomorfUITests (UI testing bundle), plus a shared Anatomorf.xcscheme.
"""

import hashlib
from pathlib import Path
from typing import Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent


def uid(seed: str) -> str:
    return hashlib.sha1(seed.encode("utf-8")).hexdigest()[:24].upper()


def collect_swift_files(rel_dir: str) -> List[str]:
    base = REPO_ROOT / rel_dir
    return sorted(str(p.relative_to(REPO_ROOT)) for p in base.rglob("*.swift"))


def generate() -> None:
    core_files = collect_swift_files("Sources/AnatomorfCore")
    app_files = collect_swift_files("Sources/AnatomorfApp")
    ui_test_files = collect_swift_files("Tests/AnatomorfUITests")
    res_swift = ["Resources/AnatomorfResources.swift"]

    # Folder references bundled into Anatomorf.app
    resource_folders = [
        ("Resources/AnatomyCatalog", "folder"),
        ("Resources/Illustrations", "folder"),
        ("Resources/AssetManifest", "folder"),
        ("Resources/Licenses", "folder"),
        ("Sources/AnatomorfApp/Resources/Assets.xcassets", "folder.assetcatalog"),
        ("Sources/AnatomorfApp/Resources/Localizable.xcstrings", "text.json.xcstrings"),
    ]

    pbx_file_refs: List[str] = []
    pbx_build_files: List[str] = []

    def add_file_ref(path: str, file_type: str, name: str = None) -> str:
        fid = uid(f"FILEREF::{path}")
        display = name or Path(path).name
        pbx_file_refs.append(
            f'\t\t{fid} /* {display} */ = {{isa = PBXFileReference; lastKnownFileType = {file_type}; name = "{display}"; path = "{path}"; sourceTree = SOURCE_ROOT; }};'
        )
        return fid

    def add_build_file(file_ref_id: str, target_tag: str, label: str) -> str:
        bid = uid(f"BUILDFILE::{target_tag}::{file_ref_id}")
        pbx_build_files.append(
            f'\t\t{bid} /* {label} */ = {{isa = PBXBuildFile; fileRef = {file_ref_id} /* {label} */; }};'
        )
        return bid

    # Products
    prod_app = uid("PROD::Anatomorf.app")
    prod_core = uid("PROD::libAnatomorfCore.a")
    prod_res = uid("PROD::libAnatomorfResources.a")
    prod_uitest = uid("PROD::AnatomorfUITests.xctest")

    pbx_file_refs.append(f'\t\t{prod_app} /* Anatomorf.app */ = {{isa = PBXFileReference; explicitFileType = wrapper.application; includeInIndex = 0; path = Anatomorf.app; sourceTree = BUILT_PRODUCTS_DIR; }};')
    pbx_file_refs.append(f'\t\t{prod_core} /* libAnatomorfCore.a */ = {{isa = PBXFileReference; explicitFileType = archive.ar; includeInIndex = 0; path = libAnatomorfCore.a; sourceTree = BUILT_PRODUCTS_DIR; }};')
    pbx_file_refs.append(f'\t\t{prod_res} /* libAnatomorfResources.a */ = {{isa = PBXFileReference; explicitFileType = archive.ar; includeInIndex = 0; path = libAnatomorfResources.a; sourceTree = BUILT_PRODUCTS_DIR; }};')
    pbx_file_refs.append(f'\t\t{prod_uitest} /* AnatomorfUITests.xctest */ = {{isa = PBXFileReference; explicitFileType = wrapper.cfbundle; includeInIndex = 0; path = AnatomorfUITests.xctest; sourceTree = BUILT_PRODUCTS_DIR; }};')

    info_plist_ref = add_file_ref("Sources/AnatomorfApp/Resources/Info.plist", "text.plist.xml")

    core_refs, core_builds = [], []
    for p in core_files:
        fid = add_file_ref(p, "sourcecode.swift")
        core_refs.append(fid)
        core_builds.append(add_build_file(fid, "Core", Path(p).name))

    res_refs, res_builds = [], []
    for p in res_swift:
        fid = add_file_ref(p, "sourcecode.swift")
        res_refs.append(fid)
        res_builds.append(add_build_file(fid, "Res", Path(p).name))

    app_refs, app_builds = [], []
    for p in app_files:
        fid = add_file_ref(p, "sourcecode.swift")
        app_refs.append(fid)
        app_builds.append(add_build_file(fid, "App", Path(p).name))

    uitest_refs, uitest_builds = [], []
    for p in ui_test_files:
        fid = add_file_ref(p, "sourcecode.swift")
        uitest_refs.append(fid)
        uitest_builds.append(add_build_file(fid, "UITests", Path(p).name))

    res_folder_refs, res_folder_builds = [], []
    for p, ftype in resource_folders:
        fid = add_file_ref(p, ftype)
        res_folder_refs.append(fid)
        res_folder_builds.append(add_build_file(fid, "AppRes", Path(p).name))

    # Framework link build files
    link_core_in_app = add_build_file(prod_core, "LinkAppCore", "libAnatomorfCore.a")
    link_res_in_app = add_build_file(prod_res, "LinkAppRes", "libAnatomorfResources.a")
    link_res_in_core = add_build_file(prod_res, "LinkCoreRes", "libAnatomorfResources.a")

    # Targets
    tgt_app = uid("TARGET::Anatomorf")
    tgt_core = uid("TARGET::AnatomorfCore")
    tgt_res = uid("TARGET::AnatomorfResources")
    tgt_uitest = uid("TARGET::AnatomorfUITests")

    # Build phases
    ph_app_src = uid("PHASE::App::Sources")
    ph_app_fw = uid("PHASE::App::Frameworks")
    ph_app_res = uid("PHASE::App::Resources")
    ph_core_src = uid("PHASE::Core::Sources")
    ph_core_fw = uid("PHASE::Core::Frameworks")
    ph_res_src = uid("PHASE::Res::Sources")
    ph_uitest_src = uid("PHASE::UITest::Sources")

    # Dependencies
    proxy_core = uid("PROXY::Core")
    proxy_res = uid("PROXY::Res")
    proxy_app = uid("PROXY::App")
    dep_app_core = uid("DEP::App::Core")
    dep_app_res = uid("DEP::App::Res")
    dep_core_res = uid("DEP::Core::Res")
    dep_uitest_app = uid("DEP::UITest::App")

    # Groups
    grp_main = uid("GROUP::Main")
    grp_products = uid("GROUP::Products")
    grp_core = uid("GROUP::Core")
    grp_app = uid("GROUP::App")
    grp_res = uid("GROUP::Resources")
    grp_tests = uid("GROUP::Tests")

    # Configs
    proj_id = uid("PROJECT::Anatomorf")
    cfg_list_proj = uid("CFGLIST::Project")
    cfg_proj_dbg = uid("CFG::Project::Debug")
    cfg_proj_rel = uid("CFG::Project::Release")

    cfg_list_app = uid("CFGLIST::App")
    cfg_app_dbg = uid("CFG::App::Debug")
    cfg_app_rel = uid("CFG::App::Release")

    cfg_list_core = uid("CFGLIST::Core")
    cfg_core_dbg = uid("CFG::Core::Debug")
    cfg_core_rel = uid("CFG::Core::Release")

    cfg_list_res = uid("CFGLIST::Res")
    cfg_res_dbg = uid("CFG::Res::Debug")
    cfg_res_rel = uid("CFG::Res::Release")

    cfg_list_uitest = uid("CFGLIST::UITest")
    cfg_uitest_dbg = uid("CFG::UITest::Debug")
    cfg_uitest_rel = uid("CFG::UITest::Release")

    def join_ids(ids: List[str], indent: str = "\t\t\t\t") -> str:
        return "\n".join(f"{indent}{i}," for i in ids)

    pbxproj = f"""// !$*UTF8*$!
{{
	archiveVersion = 1;
	classes = {{
	}};
	objectVersion = 56;
	objects = {{

/* Begin PBXBuildFile section */
{chr(10).join(pbx_build_files)}
/* End PBXBuildFile section */

/* Begin PBXContainerItemProxy section */
		{proxy_core} /* PBXContainerItemProxy */ = {{
			isa = PBXContainerItemProxy;
			containerPortal = {proj_id} /* Project object */;
			proxyType = 1;
			remoteGlobalIDString = {tgt_core};
			remoteInfo = AnatomorfCore;
		}};
		{proxy_res} /* PBXContainerItemProxy */ = {{
			isa = PBXContainerItemProxy;
			containerPortal = {proj_id} /* Project object */;
			proxyType = 1;
			remoteGlobalIDString = {tgt_res};
			remoteInfo = AnatomorfResources;
		}};
		{proxy_app} /* PBXContainerItemProxy */ = {{
			isa = PBXContainerItemProxy;
			containerPortal = {proj_id} /* Project object */;
			proxyType = 1;
			remoteGlobalIDString = {tgt_app};
			remoteInfo = Anatomorf;
		}};
/* End PBXContainerItemProxy section */

/* Begin PBXFileReference section */
{chr(10).join(pbx_file_refs)}
/* End PBXFileReference section */

/* Begin PBXFrameworksBuildPhase section */
		{ph_app_fw} /* Frameworks */ = {{
			isa = PBXFrameworksBuildPhase;
			buildActionMask = 2147483647;
			files = (
				{link_core_in_app},
				{link_res_in_app},
			);
			runOnlyForDeploymentPostprocessing = 0;
		}};
		{ph_core_fw} /* Frameworks */ = {{
			isa = PBXFrameworksBuildPhase;
			buildActionMask = 2147483647;
			files = (
				{link_res_in_core},
			);
			runOnlyForDeploymentPostprocessing = 0;
		}};
/* End PBXFrameworksBuildPhase section */

/* Begin PBXGroup section */
		{grp_main} = {{
			isa = PBXGroup;
			children = (
				{grp_app} /* AnatomorfApp */,
				{grp_core} /* AnatomorfCore */,
				{grp_res} /* Resources */,
				{grp_tests} /* Tests */,
				{grp_products} /* Products */,
			);
			sourceTree = "<group>";
		}};
		{grp_products} /* Products */ = {{
			isa = PBXGroup;
			children = (
				{prod_app},
				{prod_core},
				{prod_res},
				{prod_uitest},
			);
			name = Products;
			sourceTree = "<group>";
		}};
		{grp_app} /* AnatomorfApp */ = {{
			isa = PBXGroup;
			children = (
{join_ids(app_refs + [info_plist_ref])}
			);
			name = AnatomorfApp;
			sourceTree = "<group>";
		}};
		{grp_core} /* AnatomorfCore */ = {{
			isa = PBXGroup;
			children = (
{join_ids(core_refs)}
			);
			name = AnatomorfCore;
			sourceTree = "<group>";
		}};
		{grp_res} /* Resources */ = {{
			isa = PBXGroup;
			children = (
{join_ids(res_refs + res_folder_refs)}
			);
			name = Resources;
			sourceTree = "<group>";
		}};
		{grp_tests} /* Tests */ = {{
			isa = PBXGroup;
			children = (
{join_ids(uitest_refs)}
			);
			name = Tests;
			sourceTree = "<group>";
		}};
/* End PBXGroup section */

/* Begin PBXNativeTarget section */
		{tgt_res} /* AnatomorfResources */ = {{
			isa = PBXNativeTarget;
			buildConfigurationList = {cfg_list_res};
			buildPhases = (
				{ph_res_src},
			);
			buildRules = (
			);
			dependencies = (
			);
			name = AnatomorfResources;
			productName = AnatomorfResources;
			productReference = {prod_res};
			productType = "com.apple.product-type.library.static";
		}};
		{tgt_core} /* AnatomorfCore */ = {{
			isa = PBXNativeTarget;
			buildConfigurationList = {cfg_list_core};
			buildPhases = (
				{ph_core_src},
				{ph_core_fw},
			);
			buildRules = (
			);
			dependencies = (
				{dep_core_res},
			);
			name = AnatomorfCore;
			productName = AnatomorfCore;
			productReference = {prod_core};
			productType = "com.apple.product-type.library.static";
		}};
		{tgt_app} /* Anatomorf */ = {{
			isa = PBXNativeTarget;
			buildConfigurationList = {cfg_list_app};
			buildPhases = (
				{ph_app_src},
				{ph_app_fw},
				{ph_app_res},
			);
			buildRules = (
			);
			dependencies = (
				{dep_app_core},
				{dep_app_res},
			);
			name = Anatomorf;
			productName = Anatomorf;
			productReference = {prod_app};
			productType = "com.apple.product-type.application";
		}};
		{tgt_uitest} /* AnatomorfUITests */ = {{
			isa = PBXNativeTarget;
			buildConfigurationList = {cfg_list_uitest};
			buildPhases = (
				{ph_uitest_src},
			);
			buildRules = (
			);
			dependencies = (
				{dep_uitest_app},
			);
			name = AnatomorfUITests;
			productName = AnatomorfUITests;
			productReference = {prod_uitest};
			productType = "com.apple.product-type.bundle.ui-testing";
		}};
/* End PBXNativeTarget section */

/* Begin PBXProject section */
		{proj_id} /* Project object */ = {{
			isa = PBXProject;
			attributes = {{
				BuildIndependentTargetsInParallel = 1;
				LastSwiftUpdateCheck = 1600;
				LastUpgradeCheck = 1600;
				TargetAttributes = {{
					{tgt_uitest} = {{
						TestTargetID = {tgt_app};
					}};
				}};
			}};
			buildConfigurationList = {cfg_list_proj};
			compatibilityVersion = "Xcode 15.0";
			developmentRegion = cs;
			hasScannedForEncodings = 0;
			knownRegions = (
				cs,
				Base,
			);
			mainGroup = {grp_main};
			productRefGroup = {grp_products};
			projectDirPath = "";
			projectRoot = "";
			targets = (
				{tgt_app},
				{tgt_core},
				{tgt_res},
				{tgt_uitest},
			);
		}};
/* End PBXProject section */

/* Begin PBXResourcesBuildPhase section */
		{ph_app_res} /* Resources */ = {{
			isa = PBXResourcesBuildPhase;
			buildActionMask = 2147483647;
			files = (
{join_ids(res_folder_builds)}
			);
			runOnlyForDeploymentPostprocessing = 0;
		}};
/* End PBXResourcesBuildPhase section */

/* Begin PBXSourcesBuildPhase section */
		{ph_res_src} /* Sources */ = {{
			isa = PBXSourcesBuildPhase;
			buildActionMask = 2147483647;
			files = (
{join_ids(res_builds)}
			);
			runOnlyForDeploymentPostprocessing = 0;
		}};
		{ph_core_src} /* Sources */ = {{
			isa = PBXSourcesBuildPhase;
			buildActionMask = 2147483647;
			files = (
{join_ids(core_builds)}
			);
			runOnlyForDeploymentPostprocessing = 0;
		}};
		{ph_app_src} /* Sources */ = {{
			isa = PBXSourcesBuildPhase;
			buildActionMask = 2147483647;
			files = (
{join_ids(app_builds)}
			);
			runOnlyForDeploymentPostprocessing = 0;
		}};
		{ph_uitest_src} /* Sources */ = {{
			isa = PBXSourcesBuildPhase;
			buildActionMask = 2147483647;
			files = (
{join_ids(uitest_builds)}
			);
			runOnlyForDeploymentPostprocessing = 0;
		}};
/* End PBXSourcesBuildPhase section */

/* Begin PBXTargetDependency section */
		{dep_core_res} = {{
			isa = PBXTargetDependency;
			target = {tgt_res};
			targetProxy = {proxy_res};
		}};
		{dep_app_core} = {{
			isa = PBXTargetDependency;
			target = {tgt_core};
			targetProxy = {proxy_core};
		}};
		{dep_app_res} = {{
			isa = PBXTargetDependency;
			target = {tgt_res};
			targetProxy = {proxy_res};
		}};
		{dep_uitest_app} = {{
			isa = PBXTargetDependency;
			target = {tgt_app};
			targetProxy = {proxy_app};
		}};
/* End PBXTargetDependency section */

/* Begin XCBuildConfiguration section */
		{cfg_proj_dbg} /* Debug */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{
				CLANG_ENABLE_MODULES = YES;
				IPHONEOS_DEPLOYMENT_TARGET = 17.0;
				SDKROOT = iphoneos;
				SWIFT_OPTIMIZATION_LEVEL = "-Onone";
				SWIFT_VERSION = 6.0;
				TARGETED_DEVICE_FAMILY = "1,2";
			}};
			name = Debug;
		}};
		{cfg_proj_rel} /* Release */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{
				CLANG_ENABLE_MODULES = YES;
				IPHONEOS_DEPLOYMENT_TARGET = 17.0;
				SDKROOT = iphoneos;
				SWIFT_OPTIMIZATION_LEVEL = "-O";
				SWIFT_VERSION = 6.0;
				TARGETED_DEVICE_FAMILY = "1,2";
			}};
			name = Release;
		}};
		{cfg_res_dbg} /* Debug */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{
				PRODUCT_MODULE_NAME = AnatomorfResources;
				PRODUCT_NAME = AnatomorfResources;
				SKIP_INSTALL = YES;
			}};
			name = Debug;
		}};
		{cfg_res_rel} /* Release */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{
				PRODUCT_MODULE_NAME = AnatomorfResources;
				PRODUCT_NAME = AnatomorfResources;
				SKIP_INSTALL = YES;
			}};
			name = Release;
		}};
		{cfg_core_dbg} /* Debug */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{
				PRODUCT_MODULE_NAME = AnatomorfCore;
				PRODUCT_NAME = AnatomorfCore;
				SKIP_INSTALL = YES;
			}};
			name = Debug;
		}};
		{cfg_core_rel} /* Release */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{
				PRODUCT_MODULE_NAME = AnatomorfCore;
				PRODUCT_NAME = AnatomorfCore;
				SKIP_INSTALL = YES;
			}};
			name = Release;
		}};
		{cfg_app_dbg} /* Debug */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{
				ASSETCATALOG_COMPILER_ACCENT_COLOR_NAME = AccentColor;
				ASSETCATALOG_COMPILER_APPICON_NAME = AppIcon;
				CODE_SIGN_STYLE = Automatic;
				CURRENT_PROJECT_VERSION = 2;
				INFOPLIST_FILE = Sources/AnatomorfApp/Resources/Info.plist;
				LD_RUNPATH_SEARCH_PATHS = "$(inherited) @executable_path/Frameworks";
				MARKETING_VERSION = 2.0.0;
				PRODUCT_BUNDLE_IDENTIFIER = com.anatomorf.app;
				PRODUCT_NAME = Anatomorf;
				SWIFT_EMIT_LOC_STRINGS = YES;
			}};
			name = Debug;
		}};
		{cfg_app_rel} /* Release */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{
				ASSETCATALOG_COMPILER_ACCENT_COLOR_NAME = AccentColor;
				ASSETCATALOG_COMPILER_APPICON_NAME = AppIcon;
				CODE_SIGN_STYLE = Automatic;
				CURRENT_PROJECT_VERSION = 2;
				INFOPLIST_FILE = Sources/AnatomorfApp/Resources/Info.plist;
				LD_RUNPATH_SEARCH_PATHS = "$(inherited) @executable_path/Frameworks";
				MARKETING_VERSION = 2.0.0;
				PRODUCT_BUNDLE_IDENTIFIER = com.anatomorf.app;
				PRODUCT_NAME = Anatomorf;
				SWIFT_EMIT_LOC_STRINGS = YES;
			}};
			name = Release;
		}};
		{cfg_uitest_dbg} /* Debug */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{
				GENERATE_INFOPLIST_FILE = YES;
				PRODUCT_BUNDLE_IDENTIFIER = com.anatomorf.uitests;
				PRODUCT_NAME = AnatomorfUITests;
				TEST_TARGET_NAME = Anatomorf;
			}};
			name = Debug;
		}};
		{cfg_uitest_rel} /* Release */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{
				GENERATE_INFOPLIST_FILE = YES;
				PRODUCT_BUNDLE_IDENTIFIER = com.anatomorf.uitests;
				PRODUCT_NAME = AnatomorfUITests;
				TEST_TARGET_NAME = Anatomorf;
			}};
			name = Release;
		}};
/* End XCBuildConfiguration section */

/* Begin XCConfigurationList section */
		{cfg_list_proj} = {{
			isa = XCConfigurationList;
			buildConfigurations = (
				{cfg_proj_dbg},
				{cfg_proj_rel},
			);
			defaultConfigurationIsVisible = 0;
			defaultConfigurationName = Debug;
		}};
		{cfg_list_res} = {{
			isa = XCConfigurationList;
			buildConfigurations = (
				{cfg_res_dbg},
				{cfg_res_rel},
			);
			defaultConfigurationIsVisible = 0;
			defaultConfigurationName = Debug;
		}};
		{cfg_list_core} = {{
			isa = XCConfigurationList;
			buildConfigurations = (
				{cfg_core_dbg},
				{cfg_core_rel},
			);
			defaultConfigurationIsVisible = 0;
			defaultConfigurationName = Debug;
		}};
		{cfg_list_app} = {{
			isa = XCConfigurationList;
			buildConfigurations = (
				{cfg_app_dbg},
				{cfg_app_rel},
			);
			defaultConfigurationIsVisible = 0;
			defaultConfigurationName = Debug;
		}};
		{cfg_list_uitest} = {{
			isa = XCConfigurationList;
			buildConfigurations = (
				{cfg_uitest_dbg},
				{cfg_uitest_rel},
			);
			defaultConfigurationIsVisible = 0;
			defaultConfigurationName = Debug;
		}};
/* End XCConfigurationList section */
	}};
	rootObject = {proj_id} /* Project object */;
}}
"""

    proj_dir = REPO_ROOT / "Anatomorf.xcodeproj"
    schemes_dir = proj_dir / "xcshareddata" / "xcschemes"
    schemes_dir.mkdir(parents=True, exist_ok=True)

    (proj_dir / "project.pbxproj").write_text(pbxproj, encoding="utf-8")

    scheme = f"""<?xml version="1.0" encoding="UTF-8"?>
<Scheme
   LastUpgradeVersion = "1600"
   version = "1.7">
   <BuildAction
      parallelizeBuildables = "YES"
      buildImplicitDependencies = "YES">
      <BuildActionEntries>
         <BuildActionEntry
            buildForTesting = "YES"
            buildForRunning = "YES"
            buildForProfiling = "YES"
            buildForArchiving = "YES"
            buildForAnalyzing = "YES">
            <BuildableReference
               BuildableIdentifier = "primary"
               BlueprintIdentifier = "{tgt_app}"
               BuildableName = "Anatomorf.app"
               BlueprintName = "Anatomorf"
               ReferencedContainer = "container:Anatomorf.xcodeproj">
            </BuildableReference>
         </BuildActionEntry>
      </BuildActionEntries>
   </BuildAction>
   <TestAction
      buildConfiguration = "Debug"
      selectedDebuggerIdentifier = "Xcode.DebuggerFoundation.Debugger.LLDB"
      selectedLauncherIdentifier = "Xcode.DebuggerFoundation.Launcher.LLDB"
      shouldUseLaunchSchemeArgsEnv = "YES">
      <Testables>
         <TestableReference
            skipped = "NO">
            <BuildableReference
               BuildableIdentifier = "primary"
               BlueprintIdentifier = "{tgt_uitest}"
               BuildableName = "AnatomorfUITests.xctest"
               BlueprintName = "AnatomorfUITests"
               ReferencedContainer = "container:Anatomorf.xcodeproj">
            </BuildableReference>
         </TestableReference>
      </Testables>
   </TestAction>
   <LaunchAction
      buildConfiguration = "Debug"
      selectedDebuggerIdentifier = "Xcode.DebuggerFoundation.Debugger.LLDB"
      selectedLauncherIdentifier = "Xcode.DebuggerFoundation.Launcher.LLDB"
      launchStyle = "0"
      useCustomWorkingDirectory = "NO"
      ignoresPersistentStateOnLaunch = "NO"
      debugDocumentVersioning = "YES"
      debugServiceExtension = "internal"
      allowLocationSimulation = "YES">
      <BuildableProductRunnable
         runnableDebuggingMode = "0">
         <BuildableReference
            BuildableIdentifier = "primary"
            BlueprintIdentifier = "{tgt_app}"
            BuildableName = "Anatomorf.app"
            BlueprintName = "Anatomorf"
            ReferencedContainer = "container:Anatomorf.xcodeproj">
         </BuildableReference>
      </BuildableProductRunnable>
   </LaunchAction>
   <ProfileAction
      buildConfiguration = "Release"
      shouldUseLaunchSchemeArgsEnv = "YES"
      savedToolIdentifier = ""
      useCustomWorkingDirectory = "NO"
      debugDocumentVersioning = "YES">
      <BuildableProductRunnable
         runnableDebuggingMode = "0">
         <BuildableReference
            BuildableIdentifier = "primary"
            BlueprintIdentifier = "{tgt_app}"
            BuildableName = "Anatomorf.app"
            BlueprintName = "Anatomorf"
            ReferencedContainer = "container:Anatomorf.xcodeproj">
         </BuildableReference>
      </BuildableProductRunnable>
   </ProfileAction>
   <AnalyzeAction
      buildConfiguration = "Debug">
   </AnalyzeAction>
   <ArchiveAction
      buildConfiguration = "Release"
      revealArchiveInOrganizer = "YES">
   </ArchiveAction>
</Scheme>
"""
    (schemes_dir / "Anatomorf.xcscheme").write_text(scheme, encoding="utf-8")
    print(f"Generated Anatomorf.xcodeproj ({len(core_files)} core, {len(app_files)} app, {len(ui_test_files)} UI test Swift files).")


if __name__ == "__main__":
    generate()
