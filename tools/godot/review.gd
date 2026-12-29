extends Node3D
const DesktopProfile = preload("res://desktop_quality.gd")
## Standalone native desktop inspection; not a full gameplay system.
const SPEED = 4.5
const RUN_SPEED = 7.5
const PLAYER_RADIUS = 0.32
var player: CharacterBody3D
var camera: Camera3D
var spawn: Vector3
var yaw := 0.0
var pitch := 0.0
var label: Label
var smoke := false
var smoke_frames := 0
var movement_start: Vector3
var wall_test_start: Vector3
var test_wall: Dictionary
var frame_times: Array[float] = []
var report_timer := 0.0
var capture_active := false
var capture_elapsed := 0.0
var capture_frames: Array[float] = []
var capture_draw_calls: Array[float] = []
var capture_primitives: Array[float] = []
var capture_message := ""

func _ready() -> void:
    smoke = "--smoke" in OS.get_cmdline_user_args()
    var parsed = JSON.parse_string(FileAccess.get_file_as_string("res://collision.json"))
    if not parsed is Dictionary:
        push_error("Invalid collision metadata")
        get_tree().quit(2)
        return
    var packed := load("res://world.glb") as PackedScene
    if packed == null:
        push_error("Cannot import world")
        get_tree().quit(3)
        return
    var world_model = packed.instantiate()
    add_child(world_model)
    DesktopProfile.static_geometry(world_model)
    var road_env := WorldEnvironment.new()
    var env := Environment.new()
    var sky := Sky.new()
    var sky_mat := ProceduralSkyMaterial.new()
    sky_mat.sky_top_color = Color("#477ba8")
    sky_mat.sky_horizon_color = Color("#c1d9e8")
    sky_mat.ground_horizon_color = Color("#a5aaab")
    sky_mat.ground_bottom_color = Color("#4c5355")
    sky.sky_material = sky_mat
    env.background_mode = Environment.BG_SKY
    env.sky = sky
    env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
    env.ambient_light_energy = 0.8
    env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
    env.ssao_enabled = true
    env.glow_enabled = true
    road_env.environment = env
    add_child(road_env)
    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-48,-35,0)
    sun.light_energy = 1.65
    sun.shadow_enabled = true
    sun.directional_shadow_max_distance = 100
    add_child(sun)
    DesktopProfile.configure(env,sun,get_tree().root,true)
    for entry in parsed.colliders:
        add_box(entry.name, to_vec(entry.center), to_vec(entry.size))
        if entry.name != "ground" and test_wall.is_empty():
            test_wall = entry
    var w := float(parsed.bounds[0])
    var h := float(parsed.bounds[1])
    add_box("West boundary",Vector3(-w/2-0.2,2,0),Vector3(.4,4,h+1))
    add_box("East boundary",Vector3(w/2+0.2,2,0),Vector3(.4,4,h+1))
    add_box("North boundary",Vector3(0,2,-h/2-0.2),Vector3(w+1,4,.4))
    add_box("South boundary",Vector3(0,2,h/2+0.2),Vector3(w+1,4,.4))
    player = CharacterBody3D.new()
    player.name = "Review player"
    var shape := CapsuleShape3D.new()
    shape.height = 1.75
    shape.radius = PLAYER_RADIUS
    var coll := CollisionShape3D.new()
    coll.shape = shape
    coll.position.y = .875
    player.add_child(coll)
    add_child(player)
    spawn = to_vec(parsed.spawn)
    player.position = spawn
    camera = Camera3D.new()
    camera.position.y = 1.62
    camera.fov = 78
    camera.current = true
    camera.far = 2500
    player.add_child(camera)
    if not smoke:
        Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
    var hud := CanvasLayer.new()
    var panel := PanelContainer.new()
    panel.position = Vector2(18,18)
    var style := StyleBoxFlat.new()
    style.bg_color = Color(0.035,0.06,0.08,.88)
    style.corner_radius_top_left = 12
    style.corner_radius_top_right = 12
    style.corner_radius_bottom_left = 12
    style.corner_radius_bottom_right = 12
    style.content_margin_left = 17
    style.content_margin_right = 17
    style.content_margin_top = 12
    style.content_margin_bottom = 12
    panel.add_theme_stylebox_override("panel",style)
    label = Label.new()
    label.add_theme_font_size_override("font_size",18)
    panel.add_child(label)
    hud.add_child(panel)
    add_child(hud)
    label.text = "DESKTOP REVIEW\nWASD · mouse look · Shift run · Esc release · R reset"
    if smoke:
        print("STUDIO_SMOKE loaded world and ", parsed.colliders.size(), " colliders")
        movement_start = player.position

func to_vec(values: Array) -> Vector3:
    return Vector3(float(values[0]),float(values[1]),float(values[2]))

func add_box(title: String, center: Vector3, dimensions: Vector3) -> void:
    var body := StaticBody3D.new()
    body.name = title
    var shape := BoxShape3D.new()
    shape.size = dimensions
    var collider := CollisionShape3D.new()
    collider.shape = shape
    body.add_child(collider)
    add_child(body)
    body.position = center

func _unhandled_input(event: InputEvent) -> void:
    if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
        yaw -= event.relative.x * .0024
        pitch = clampf(pitch - event.relative.y * .0024,-1.45,1.45)
        player.rotation.y = yaw
        camera.rotation.x = pitch
    if event is InputEventKey and event.pressed and not event.echo:
        if event.keycode == KEY_ESCAPE:
            Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
        elif event.keycode == KEY_F9:
            if not capture_active:
                capture_active = true
                capture_elapsed = 0
                capture_frames.clear()
                capture_draw_calls.clear()
                capture_primitives.clear()
                capture_message = "Recording desktop benchmark (60 seconds)"
        elif event.keycode == KEY_F10:
            var path := "user://review-" + str(Time.get_unix_time_from_system()).replace(".","-") + ".png"
            var result := get_viewport().get_texture().get_image().save_png(path)
            capture_message = "Capture saved: " + ProjectSettings.globalize_path(path) if result == OK else "Capture failed"
        elif event.keycode == KEY_R:
            player.position = spawn
            player.velocity = Vector3.ZERO
            yaw = 0
            pitch = 0
            player.rotation.y = 0
            camera.rotation.x = 0
    if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
        Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _physics_process(delta: float) -> void:
    if player == null: return
    if smoke:
        smoke_step(delta)
        return
    var direction := Vector2.ZERO
    if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
        direction = Vector2(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W))).normalized()
    var speed := RUN_SPEED if Input.is_physical_key_pressed(KEY_SHIFT) else SPEED
    var velocity := player.basis * Vector3(direction.x,0,direction.y) * speed
    player.velocity.x = move_toward(player.velocity.x,velocity.x,delta*24)
    player.velocity.z = move_toward(player.velocity.z,velocity.z,delta*24)
    player.velocity.y -= 9.81*delta
    player.move_and_slide()
    if player.position.y < -10:
        player.position = spawn
        player.velocity = Vector3.ZERO

func _process(delta: float) -> void:
    if smoke or label == null: return
    frame_times.append(delta*1000)
    if frame_times.size()>240: frame_times.pop_front()
    if capture_active:
        capture_elapsed += delta
        capture_frames.append(delta*1000)
        capture_draw_calls.append(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
        capture_primitives.append(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
        capture_message = "Recording desktop benchmark: %.0f / 60 s" % capture_elapsed
        if capture_elapsed >= 60:
            save_benchmark()
    report_timer += delta
    if report_timer > .5:
        report_timer = 0
        var arr := frame_times.duplicate()
        arr.sort()
        var p95: float = arr[mini(arr.size()-1,int(floor((arr.size()-1)*.95)))]
        label.text = "DESKTOP REVIEW   %d FPS  |  %.1f ms p95\nWASD · mouse look · Shift run · Esc release · R reset\nF9 record 60s benchmark · F10 save screenshot\n%s" % [Engine.get_frames_per_second(),p95,capture_message]

func percentile(samples: Array[float], q: float) -> float:
    if samples.is_empty(): return 0
    var sorted := samples.duplicate()
    sorted.sort()
    return sorted[mini(sorted.size()-1,int(floor((sorted.size()-1)*q)))]

func save_benchmark() -> void:
    capture_active = false
    var window_size := DisplayServer.window_get_size()
    var record := {
        "profile": "desktop",
        "duration_seconds": capture_elapsed,
        "frame_count": capture_frames.size(),
        "average_fps": capture_frames.size()/capture_elapsed,
        "median_frame_ms": percentile(capture_frames,.5),
        "p95_frame_ms": percentile(capture_frames,.95),
        "p99_frame_ms": percentile(capture_frames,.99),
        "p95_draw_calls": percentile(capture_draw_calls,.95),
        "p95_render_primitives": percentile(capture_primitives,.95),
        "resolution": [window_size.x,window_size.y],
        "gpu": RenderingServer.get_video_adapter_name(),
        "os": OS.get_name(),
        "cpu": OS.get_processor_name(),
        "renderer": RenderingServer.get_current_rendering_method(),
        "engine_version": Engine.get_version_info().string,
        "route": "operator-controlled; record route separately"
    }
    var filename := "user://benchmark-" + str(Time.get_unix_time_from_system()).replace(".","-") + ".json"
    var stream := FileAccess.open(filename,FileAccess.WRITE)
    if stream == null:
        capture_message = "Benchmark save failed"
        return
    stream.store_string(JSON.stringify(record,"  "))
    stream.close()
    capture_message = "Benchmark saved: " + ProjectSettings.globalize_path(filename)

func smoke_step(delta: float) -> void:
    smoke_frames += 1
    # Move along the known free forward corridor in the original fixture.
    if smoke_frames <= 45:
        player.velocity.x = 0
        player.velocity.z = -SPEED
        player.velocity.y -= 9.81*delta
        player.move_and_slide()
    elif smoke_frames == 46:
        var moved := absf(player.position.z-movement_start.z)
        if moved < 1.0 or moved > 5.0 or not player.is_on_floor():
            push_error("Walk/ground check failed: "+str(moved))
            get_tree().quit(4)
            return
        if test_wall.is_empty():
            get_tree().quit(5)
            return
        var center := to_vec(test_wall.center)
        var size := to_vec(test_wall.size)
        player.position = Vector3(center.x+size.x/2+1.5,.1,center.z)
        player.velocity = Vector3.ZERO
        wall_test_start = player.position
    elif smoke_frames <= 105:
        player.velocity.x = -SPEED
        player.velocity.z = 0
        player.velocity.y -= 9.81*delta
        player.move_and_slide()
    elif smoke_frames == 106:
        var boundary := to_vec(test_wall.center).x+to_vec(test_wall.size).x/2
        if player.position.x < boundary + PLAYER_RADIUS - .04 or player.position.x > boundary+PLAYER_RADIUS+.25:
            push_error("Wall collision check failed: "+str(player.position.x))
            get_tree().quit(6)
            return
        if not is_equal_approx(percentile([1.0,2.0,10.0,20.0],.95),10.0):
            get_tree().quit(7)
            return
        print("STUDIO_SMOKE_PASS grounded movement, solid wall collision; x=",player.position.x," boundary=",boundary)
        get_tree().quit(0)
