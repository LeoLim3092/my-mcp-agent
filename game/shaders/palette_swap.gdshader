shader_type canvas_item;
// Recolours exact palette entries (sprites use a fixed palette with hard
// alpha, so an exact match is safe). Used for accent and trim colour options.

const int MAX_SWAPS = 8;
uniform int swap_count = 0;
uniform vec3 src_colors[MAX_SWAPS];
uniform vec3 dst_colors[MAX_SWAPS];
uniform vec4 flash_color = vec4(1.0, 1.0, 1.0, 0.0);

void fragment() {
	// COLOR already holds texture * modulate here.
	vec4 c = COLOR;
	for (int i = 0; i < MAX_SWAPS; i++) {
		if (i >= swap_count) break;
		if (distance(c.rgb, src_colors[i]) < 0.02) {
			c.rgb = dst_colors[i];
			break;
		}
	}
	c.rgb = mix(c.rgb, flash_color.rgb, flash_color.a);
	COLOR = c;
}
