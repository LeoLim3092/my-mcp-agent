shader_type canvas_item;
// Erases hair pixels where the equipped hat's hair mask is opaque.
// The hair sprite samples one 128 px cell of its head sheet; the mask cell
// for the same direction and head pose lines up pixel for pixel.

uniform sampler2D mask_tex : filter_nearest;
uniform bool use_mask = false;
uniform vec2 hair_cell_origin;   // px, in the hair sheet
uniform vec2 mask_cell_origin;   // px, in the mask sheet
uniform vec2 hair_sheet_size;
uniform vec2 mask_sheet_size;

void fragment() {
	if (use_mask) {
		vec2 local = UV * hair_sheet_size - hair_cell_origin;
		float m = texture(mask_tex, (mask_cell_origin + local) / mask_sheet_size).a;
		if (m > 0.5) {
			COLOR.a = 0.0;
		}
	}
}
