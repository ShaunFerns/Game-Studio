extends RefCounted
## Reusable Studio Forward+ quality profile. Keep the master unscaled by default.
static func configure(env: Environment, sun: DirectionalLight3D, root: Window, cinematic: bool = true) -> void:
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.15
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.9
	var forward := RenderingServer.get_current_rendering_method() == "forward_plus"
	env.ssao_enabled = forward
	env.ssao_radius = 1.45
	env.ssao_intensity = 1.5
	env.ssao_power = 1.3
	env.ssao_light_affect = 0.20
	env.ssao_ao_channel_affect = 0.35
	env.ssil_enabled = cinematic and forward
	env.ssil_radius = 3.2
	env.ssil_intensity = 0.65
	env.ssr_enabled = forward
	env.ssr_max_steps = 96 if cinematic else 48
	env.ssr_depth_tolerance = 0.18
	env.sdfgi_enabled = cinematic and forward
	env.sdfgi_use_occlusion = true
	env.sdfgi_min_cell_size = 0.36
	env.sdfgi_cascades = 4
	env.sdfgi_energy = 0.75
	env.glow_enabled = true
	env.glow_intensity = 0.14
	env.glow_bloom = 0.05
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_blend_splits = true
	sun.directional_shadow_max_distance = 145.0
	sun.shadow_bias = 0.055
	sun.shadow_normal_bias = 0.75
	sun.shadow_blur = 1.25
	root.use_taa = cinematic and forward
	root.msaa_3d = Viewport.MSAA_DISABLED if cinematic and forward else Viewport.MSAA_2X
	root.scaling_3d_scale = 1.0
static func static_geometry(node: Node) -> void:
	if node is MeshInstance3D:
		node.gi_mode = GeometryInstance3D.GI_MODE_STATIC
	for child in node.get_children():
		static_geometry(child)
static func add_probe(parent: Node3D, center: Vector3, extent: Vector3) -> ReflectionProbe:
	var probe := ReflectionProbe.new()
	probe.name = "Studio architectural reflection probe"
	probe.size = extent
	probe.update_mode = ReflectionProbe.UPDATE_ONCE
	probe.box_projection = true
	probe.enable_shadows = true
	probe.max_distance = 95.0
	probe.intensity = 0.85
	probe.blend_distance = 5.0
	parent.add_child(probe)
	probe.position = center
	return probe
