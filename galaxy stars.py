"""
☆ Galaxy Stars by Nyther ☆

Basically this is just a toy, a visual treat for your mind
All you do is try to connect with as many stars as you can by touching the screen. Your touch has a range and the game keeps track of your top score, that's it.'
"""

# Imports
import sys
import pygame as pg
import math
import random as rd


# Init
pg.init()
pg.display.set_caption("Galaxy Stars")


# Functions ----------------
# Angle
def get_angle(start_point, arc_rect, ratio = 0):
    vector_x = start_point[0] - arc_rect.center[0]
    vector_y = start_point[1] - arc_rect.center[1]
    if ratio == 0:
    	angle = math.atan2(-vector_y, vector_x)
    else:
    	angle = math.atan2(-vector_y, vector_x / ratio)
    return angle


# Constants -----------------
screen_size = pg.display.get_desktop_sizes()[0]
surface = pg.display.set_mode(screen_size, pg.SCALED | pg.FULLSCREEN) # Resolution is ignored on Android
ui_surface = surface.copy()

clock = pg.time.Clock()
framerate = 60

w = surface.get_width()
h = surface.get_height()
CENTER = surface.get_rect().center

bg_color = pg.Color((0,0,0))
touched = False

stars = []
star_move_speed = 0.6
star_max_radius = 10
edge_border = star_max_radius + 5
star_move_vector = pg.math.Vector2(0.1,0.1)
star_target_move_vector = pg.math.Vector2(0,0)
vis_star_count = 0
max_star_count = 0

planet_pos = pg.math.Vector2(w/2, h/2)
moon_pos = pg.math.Vector2(planet_pos)

STAR_PULSE_EVENT = 24
STAR_MOVE_EVENT = 25
COLOR_SHIFT_EVENT = 26
SECONDS_EVENT = 27
pg.time.set_timer(STAR_PULSE_EVENT, 32) # ticks at 30 fps
pg.time.set_timer(STAR_MOVE_EVENT, 16) # ticks at 60 fps
pg.time.set_timer(COLOR_SHIFT_EVENT, 16) # ticks at 60 fps
pg.time.set_timer(SECONDS_EVENT, 1000) # ticks once per second
line_color = pg.Color(0,0,0)
stats_font = pg.font.Font(None, 70)
desc_font = pg.font.Font(None, 35)


# Settings ---------------------
star_amount = 200
max_target_vector = 5
paralax_layers = 3
planet_size = 150


# Setting the stars -----------------
for _ in range(star_amount):
	star = {
	"pos" : pg.Vector2(
		rd.randint(edge_border, w),
		rd.randint(edge_border,h)),
	"radius" : 0, # gets set when drawing
	"layer" : rd.randint(0, paralax_layers)
	}
	stars.append(star)
stars.sort(key = lambda star: star["layer"])


# Drawing Functions -------
# Planet
def draw_planet():
	moon_size = planet_size/5
	outlines = 5
	
	# surfaces
	back_surf = pg.Surface(surface.get_size())
	back_surf.set_colorkey("black")
	front_surf = pg.Surface(surface.get_size())
	front_surf.set_colorkey("black")
	planet_surf = pg.Surface(surface.get_size())
	planet_surf.set_colorkey("black")
	moon_surf = pg.Surface(surface.get_size())
	moon_surf.set_colorkey("black")
	
	
	# outlines
	for i in range(outlines*2):
		color = pg.Color(100,50,25,0).lerp((255,150,50,255), abs(math.sin((i+10)/3)))
			
		ring_rect = pg.Rect(0, 0, planet_size*4, 0)
		ring_rect.center = planet_pos
		ring_rect.inflate_ip((0,(planet_pos.y - h/2)))
		ring_rect.normalize()
		ring_rect.inflate_ip(i*5,i*5)
		
		# Back ring
		s_angle = get_angle(ring_rect.midright, ring_rect)
		e_angle = get_angle(ring_rect.midleft, ring_rect)
		pg.draw.arc(back_surf, color, ring_rect.move(0,(8/planet_pos.y)+2), s_angle, e_angle, 8) # shiftes the rect so the arcs connect better
	
		# Front ring
		s_angle = get_angle(ring_rect.midleft, ring_rect)
		e_angle = get_angle(ring_rect.midright, ring_rect)
		pg.draw.arc(front_surf, color, ring_rect, s_angle, e_angle, 8)
		
	# Planet
	pg.draw.circle(planet_surf, "white", planet_pos, planet_size-5)
	pg.draw.circle(planet_surf, (1,1,1), planet_pos, planet_size-7)
	
	for i in range(outlines):
		color = pg.Color(255,180,50,255).lerp((90,30,30,0), i/outlines)
		pg.draw.circle(planet_surf, color, planet_pos, planet_size+(i*5), 5)
	
	# Moon
	pg.draw.circle(moon_surf, (1,1,1), moon_pos, moon_size-2)
	pg.draw.circle(moon_surf, "white", moon_pos, moon_size-2, 2)
	
	for i in range(outlines):
		color = pg.Color(255,180,50,255).lerp(pg.Color(90,30,30,0), i/outlines)
		pg.draw.circle(moon_surf, color, moon_pos, moon_size+(i*2),2)
	
	blits = [
		(front_surf, (0,0)),
		(planet_surf, (0,0)),
		(moon_surf, (0,0)),
		(back_surf, (0,0))
		]
	
	# swaps the rings
	if planet_pos.y > h/2:
		blits.append(blits[0])
		blits.insert(0, blits[-2])
		blits.pop(1)
		blits.pop(-2)
		
	# moon orbit
	moon_step = planet_pos.xy
	moon_step += math.sin(pg.time.get_ticks()/800) * pg.math.Vector2(260, -100)
	if moon_step.y < moon_pos.y:
	#if moon_pos.y > planet_pos.y/2:
		blits.insert(1, blits[2])
		blits.pop(-2)
		
	surface.blits(blits)
	
# Stars
def draw_stars(layers):
	for index, star in enumerate([star for star in stars if star["layer"] in layers]):
		color = pg.Color("white")
		color.hsva = (0, 0, 100-(star["layer"]*35))
		
		guide_rect = pg.Rect((star["pos"]-(star["radius"],star["radius"])),(star["radius"]*2,star["radius"]*2))
		guide_rect.inflate_ip((star["radius"] * 1,star["radius"] * 2))
		#pg.draw.rect(surface, "cyan", guide_rect, 1) #debug
		
		rects = [guide_rect.copy() for _ in range(4)]
		rects[0].bottomright = guide_rect.center + pg.math.Vector2(1,1)
		rects[1].bottomleft = guide_rect.center + pg.math.Vector2(-1,1)
		rects[2].topleft = guide_rect.center + pg.math.Vector2(-1,-1)
		rects[3].topright = guide_rect.center + pg.math.Vector2(1,-1)
		
		angles = [
			(rects[0].midbottom, rects[0].midright),
			(rects[1].midleft, rects[1].midbottom),
			(rects[2].midtop, rects[2].midleft),
			(rects[3].midright, rects[3].midtop)
			]
		
		for rect, angle in zip(rects, angles):
			sangle = get_angle(angle[0], rect)
			eangle = get_angle(angle[1], rect)
			pg.draw.arc(surface, color, rect, sangle, eangle, 2)
			#pg.draw.rect(surface, "cyan", rect, 1) #debug

# Compass
def draw_compass():
	comp_radius = 100
	comp_pos = (comp_radius * 1.8, h-comp_radius * 1.8)
	comp_vector = star_move_vector * (comp_radius/max_target_vector)
	
	if comp_vector.length() > comp_radius:
		comp_vector = star_move_vector.normalize() * (comp_radius)
		
	comp_vector *= -1
		
	comp_base = pg.draw.circle(surface, (35,35,35), comp_pos, comp_radius)
	pg.draw.circle(surface, "white", comp_pos, comp_radius, 5)
	pg.draw.line(surface, "white", comp_base.center, comp_base.center - comp_vector, 8)
	pg.draw.circle(surface, "white", comp_base.center, 5)
	pg.draw.circle(surface, "white", comp_base.center - comp_vector, 4)
	
	# star counter
	if vis_star_count == 0:
		count_color = "red"
	elif vis_star_count >= 10:
		count_color = "yellow"
	else:
		count_color = "white"
		
	top_text = desc_font.render("TOP", True, "white")
	count_text = desc_font.render("STARS", True, "white")
	
	count_value = stats_font.render(str(vis_star_count), True, count_color)
	count_rect = count_value.get_rect(bottomleft=comp_base.bottomright)
	
	surface.blit(count_value, count_rect)
	
	max_count_value = stats_font.render(str(max_star_count), True, "orange")
	max_count_rect = max_count_value.get_rect(topleft=comp_base.topright)
	
	top_rect = top_text.get_rect(midbottom=max_count_rect.midtop)
	count_text_rect = count_text.get_rect(midtop=count_rect.midbottom)
	
	surface.blit(max_count_value, max_count_rect)
	surface.blit(top_text, top_rect)
	surface.blit(count_text, count_text_rect)

# Planet Projector
def draw_planet_projection():
	radius = 50
	proj_pos = pg.Vector2(w-100, h-100)
	vector = pg.Vector3(0, 0, 0)
	vector.x = max(abs(planet_pos.x - w/2), 1)
	vector.y = min(max(abs(planet_pos.y - h/2), 1)%h, radius*2)
	vector.z = (1)
	# vector.normalize_ip()
	
	# X
	# X_w = min(abs(planet_pos.x - w/2), radius*2)
	X_w = vector.x
	X_h = radius*2
	
	X_size = pg.Vector2(X_w, X_h)
	X_rect = pg.Rect((0, 0), X_size)
	X_rect.normalize()
	X_rect.center = proj_pos
	
	# pg.draw.ellipse(surface, "red", X_rect, 3)
	
	# Y
	Y_w = radius*2
	# Y_h = min(abs(planet_pos.y - h/2), radius*2)
	Y_h = vector.y

	Y_size = pg.Vector2(Y_w, Y_h)
	Y_rect = pg.Rect((0, 0), Y_size)
	Y_rect.normalize()
	Y_rect.center = proj_pos
	
	pg.draw.ellipse(surface, "green", Y_rect, 3)

	# Z
	Z_w = min((radius*2) - (planet_pos.x - w/2), radius*2)
	Z_h = radius*2
	
	Z_size = pg.Vector2(Z_w, Z_h)
	Z_rect = pg.Rect((0, 0), Z_size)
	Z_rect.normalize()
	Z_rect.center = proj_pos
	
	# pg.draw.ellipse(surface, "blue", Z_rect, 3)

# Speedometer
def draw_speedometer():
	speed_value = stats_font.render(str(star_move_speed), True, "white")
	speed_text = desc_font.render("SPEED", True, "white")
	
	speed_value_rect = speed_value.get_rect(midtop=(w/2, 10))
	speed_value_rect.move_ip(0,50) # edge width
	speed_box = pg.Rect(speed_value_rect)
	speed_box.width = 100 # fixed width
	speed_box.inflate_ip(20, 10)
	speed_box.center = speed_value_rect.center
	
	points = [speed_box.topleft,
					speed_box.topright,
					speed_box.bottomright,
					speed_box.bottomleft]
	points = [pg.math.Vector2(point) for point in points]
	points[0].x -= 15
	points[1].x += 15
	
	pg.draw.polygon(surface, (35,35,35), points)
	pg.draw.polygon(surface, "white", points, 5)
	
	speed_text_rect = speed_text.get_rect(midtop=speed_box.midbottom)
	speed_text_rect.move_ip(0,5)
	
	surface.blit(speed_value, speed_value_rect)
	surface.blit(speed_text, speed_text_rect)
	
	# Speed bars
	bar_count = int(star_move_speed // 0.5)
	if bar_count > 8: bar_count = 8
	
	points_L = []
	points_R = []
	for point in points: # dont't ask me why but just copying doesn't work
		points_L.append(pg.math.Vector2(point))
		points_R.append(pg.math.Vector2(point))
		
	for i in range(bar_count):
		if i in (0,1):
			color = "green"
		elif i in (6,7):
			color = "red"
		else:
			color = "yellow"
			
		points_L[0].x -= 50 # bar spacing
		points_L[1].x = points_L[0].x + 35 # bar width
		points_L[2].x = points_L[1].x + 15
		points_L[3].x = points_L[0].x + 15
		pg.draw.polygon(surface, color, points_L)
		
		points_R[1].x += 50 # bar spacing
		points_R[0].x = points_R[1].x - 35 # bar width
		points_R[2].x = points_R[1].x - 15
		points_R[3].x = points_R[0].x - 15
		pg.draw.polygon(surface, color, points_R)

# Edge Border
def draw_edge_border():
	color = pg.Color("blue")
	speed = 300
	shift = -200
	width = 8
	max_value = 80
	
	for i in range(5):
		value = abs(math.sin((pg.time.get_ticks() + (i*shift))/speed) * max_value)
		color.hsva = (230, 100, value)
		
		pg.draw.rect(ui_surface, color, pg.Rect(i*width, i*width, w-i*width*2, h-i*width*2), width)


# Touch Circle
def draw_touch_circle():
	if not touched:
		global vis_star_count
		vis_star_count = 0
	if touched:
		touch_pos = pg.math.Vector2(pg.mouse.get_pos())
		pg.draw.circle(surface, "white", touch_pos, 40, 4)
	
		# Lines
		# only visible starts in range
		visible_stars = [star for star in stars if star["pos"].distance_to(touch_pos) <= 200] # range
		visible_stars = [star for star in visible_stars if star["radius"] > 1]
		visible_stars = [star for star in visible_stars if not star["pos"].distance_to(planet_pos) < planet_size + 15] # Need to make stars in front of planet show
		
		vis_star_count = len(visible_stars)
		global max_star_count
		max_star_count = max(max_star_count, vis_star_count)
		for star in visible_stars:
			vstar_pos = star["pos"]
			
			# rect around points
			vertice1 = (min(vstar_pos.x, touch_pos.x), min(vstar_pos.y, touch_pos.y))
			vertice2 = (abs(vstar_pos.x - touch_pos.x), abs(vstar_pos.y - touch_pos.y))
			arc_rect = pg.Rect(vertice1, vertice2)
			
			# ratio = arc_rect.w / max(arc_rect.h, 1) # unused
			
			# Arc quadrants
			#TL
			if (vstar_pos.x <= touch_pos.x and vstar_pos.y <= touch_pos.y):
				arc_rect.left -= arc_rect.width
				arc_rect.width *= 2
				arc_rect.height *= 2
				start_angle = get_angle(touch_pos, arc_rect)
				stop_angle = get_angle(vstar_pos, arc_rect)
			#TR
			elif (vstar_pos.x > touch_pos.x and vstar_pos.y < touch_pos.y):
				arc_rect.width *= 2
				arc_rect.height *= 2
				start_angle = get_angle(vstar_pos, arc_rect)
				stop_angle = get_angle(touch_pos, arc_rect)
			#BR
			elif (vstar_pos.x > touch_pos.x and vstar_pos.y > touch_pos.y):
				arc_rect.height *= 2
				arc_rect.left -= arc_rect.width
				arc_rect.width *= 2
				start_angle = get_angle(vstar_pos, arc_rect)
				stop_angle = get_angle(touch_pos, arc_rect)
			#BL
			else:
				arc_rect.height *= 2
				arc_rect.width *= 2
				start_angle = get_angle(touch_pos, arc_rect)
				stop_angle = get_angle(vstar_pos, arc_rect)
			
			mult = 20 * star["layer"]
			global line_color
			line_color -= pg.Color((mult,mult,mult))
			pg.draw.arc(surface, line_color, arc_rect, start_angle, stop_angle, 5)
			#pg.draw.line(surface, (255,0,0), touch_pos, vstar_pos, 3) # debug
			#pg.draw.rect(surface, (0,255,0), arc_rect, 3) #debug

# UI
def draw_UI():
	ui_surface.fill("pink")
	ui_surface.set_colorkey("pink")
	
	draw_edge_border()
	draw_speedometer()
	draw_compass()
	#draw_planet_projection() # broken
	draw_touch_circle()
	
	surface.blit(ui_surface, (0, 0))
	
# Game loop ---------------
while True:
	
	# Events ----------------
	for ev in pg.event.get():
		
		# Exit
		if ev.type == pg.QUIT:
			pg.quit()
			sys.exit()

			# ESC to exit
		elif ev.type == pg.KEYDOWN:
			if ev.key == pg.K_ESCAPE:
				pg.quit()
				sys.exit()

		# Touching
		elif ev.type == pg.MOUSEBUTTONDOWN:
			touched = True
		elif ev.type == pg.MOUSEBUTTONUP:
			touched = False
		
		# Every second
		elif ev.type == SECONDS_EVENT:
			star_move_speed = round(star_move_speed + 0.01, 2)
			
		# Star resize
		elif ev.type == STAR_PULSE_EVENT:
			for index, star in enumerate(stars):
				new_radius = math.sin((pg.time.get_ticks() + index * 500) / 1000) # pulsating effect
				new_radius *= math.sin(index) * (star_max_radius - star["layer"] * 0.2) # resizing
				star["radius"] = new_radius
				# WITNESS MY MATH POWERS!!!
				
		# Star movement
		elif ev.type == STAR_MOVE_EVENT:
			star_move_vector = star_move_vector.lerp(star_target_move_vector, 0.01)
			if star_move_vector.distance_to(star_target_move_vector) < 0.1:
				star_target_move_vector = pg.math.Vector2(rd.uniform(-max_target_vector,max_target_vector), rd.uniform(-max_target_vector,max_target_vector))
			
			for index, star in enumerate(stars):
				paralax = star["layer"] * -0.15
				new_pos = star_move_vector * (star_move_speed + paralax + (index % 2))
				
				star["pos"] -= new_pos
				
				if star["pos"].x > w:
					star["pos"].x = 0
				elif star["pos"].x < 0:
					star["pos"].x = w
				if star["pos"].y > h:
					star["pos"].y = 0
				elif star["pos"].y < 0:
					star["pos"].y = h
			
			# planet movement
			planet_pos += (star_move_vector * -1) * (star_move_speed * 0.1)
			moon_pos = planet_pos.xy
			moon_pos += math.sin(pg.time.get_ticks()/800) * pg.math.Vector2(260, -100)
			
		# Rainbow line color
		elif ev.type == COLOR_SHIFT_EVENT:
			line_color.hsva = ((pg.time.get_ticks() * 0.3) % 360,100,100,50)
	# Tick Tock
	clock.tick(framerate)
	

	# Drawing -----------------
	surface.fill(bg_color)
	
	draw_stars([2])
	draw_planet()
	draw_stars([0, 1])
	
	draw_UI()
	
	# End
	try:
		pg.display.update()
	except:
		# closes the game when it cant update due to screen being locked or something else
		pg.quit()
		sys.exit()

	rd.seed() #resets the seed
	