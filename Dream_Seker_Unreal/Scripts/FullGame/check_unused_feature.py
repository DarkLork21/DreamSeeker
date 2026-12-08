import unreal
r=unreal.AssetRegistryHelpers.get_asset_registry();r.search_all_assets(True);assets=r.get_assets_by_class(unreal.TopLevelAssetPath('/Script/GameFeatures','GameFeatureData'),True);assert not assets,str(assets)
unreal.log('FULL_GAME_UNUSED_GAMEFEATURE_CONFIRMED assets=0')
