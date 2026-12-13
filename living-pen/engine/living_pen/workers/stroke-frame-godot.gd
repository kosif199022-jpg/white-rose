extends SceneTree

func _initialize() -> void:
	var argv = OS.get_cmdline_user_args()
	if argv.size() != 1:
		quit(2)
		return
	if argv[0] == "geometry":
		var knots := PackedVector2Array([Vector2(10, 12), Vector2(25, 70), Vector2(75, 70), Vector2(90, 12)])
		var pts := []
		for i in range(17):
			var t := float(i)/16
			var p := knots[0].bezier_interpolate(knots[1],knots[2],knots[3],t)
			pts.append([p.x,p.y])
		print("PEN_RECEIPT " + JSON.stringify(pts))
		quit()
		return
	if argv[0] not in ["build","verify"]:
		quit(2)
		return
	var file := FileAccess.open("res://packet.json", FileAccess.READ)
	if not file or file.get_length() > 2000000:
		quit(3)
		return
	var packet = JSON.parse_string(file.get_as_text())
	if not packet is Dictionary or packet.get("schema") != "living-pen.stroke-frame.v1" or not packet.get("paths") is Array or packet.paths.is_empty():
		quit(3)
		return
	var scene_path := "res://living-pen.tscn"
	if argv[0] == "build":
		if FileAccess.file_exists(scene_path):
			quit(4)
			return
		var art := Node2D.new()
		art.name = "LivingPen"
		for row in packet.paths:
			var stroke := Line2D.new()
			stroke.set_meta("living_pen_stroke_id",row.id)
			stroke.width = row.width_mpx/1000.0
			stroke.default_color = Color(row.color[0]/255.0,row.color[1]/255.0,row.color[2]/255.0,row.opacity_permille/1000.0)
			for p in row.points:
				stroke.add_point(Vector2(p[0]/1000.0,p[1]/1000.0))
			art.add_child(stroke)
			stroke.owner = art
		var scene := PackedScene.new()
		var code := scene.pack(art)
		if code == OK:
			code = ResourceSaver.save(scene, scene_path)
		art.free()
		quit(0 if code == OK else 4)
		return
	var packed := load(scene_path) as PackedScene
	if packed == null:
		quit(4)
		return
	var art := packed.instantiate()
	if art.get_child_count() != packet.paths.size():
		art.free()
		quit(4)
		return
	var total := 0
	for i in range(packet.paths.size()):
		var row = packet.paths[i]
		var stroke := art.get_child(i) as Line2D
		if stroke == null or stroke.get_meta("living_pen_stroke_id") != row.id or stroke.get_point_count() != row.points.size():
			art.free()
			quit(4)
			return
		for j in range(stroke.get_point_count()):
			var p = row.points[j]
			if stroke.get_point_position(j).distance_to(Vector2(p[0]/1000.0,p[1]/1000.0)) > 0.00001:
				art.free()
				quit(4)
				return
			total += 1
	art.free()
	print("PEN_RECEIPT " + JSON.stringify({"native_type":"Line2D","strokes":packet.paths.size(),"points":total}))
	quit()
