// ATHLETE SPIDER SENSE - Parametric 3D Printable Enclosure (OpenSCAD)
// Recommended Material: PETG or ABS (0.2 mm layer height, 25% infill)
// Export STL: Open in OpenSCAD -> F6 (Render) -> File -> Export as STL

$fn = 36;

// Outer Housing Dimensions (mm)
L = 68;
W = 44;
H_bot = 11;
H_top = 8;
wall = 2.0;
r_corner = 5.0;

module rounded_box(len, wid, ht, rad) {
    hull() {
        for (x = [rad, len - rad])
            for (y = [rad, wid - rad])
                translate([x, y, 0]) cylinder(r = rad, h = ht);
    }
}

module strap_loop() {
    difference() {
        cube([5, 40, 4], center = true);
        cube([3, 38.5, 5], center = true);
    }
}

module bottom_housing() {
    difference() {
        union() {
            rounded_box(L, W, H_bot, r_corner);
            // 38mm Smart Armband Strap Loops
            translate([-2.5, W/2, 3]) strap_loop();
            translate([L + 2.5, W/2, 3]) strap_loop();
        }
        // Inner cavity
        translate([wall, wall, wall])
            rounded_box(L - 2*wall, W - 2*wall, H_bot, r_corner - 1);

        // MAX30102 Optical PPG Window (skin-facing bottom)
        translate([L/2 - 7, W/2 - 5, -0.5])
            cube([14, 10, wall + 1]);

        // Silicone Gasket Recess around PPG Window
        translate([L/2 - 9, W/2 - 7, -0.2])
            cube([18, 14, 0.9]);

        // BME280 Side Air-Vent Slot (for ePTFE breathable membrane)
        translate([L - wall - 1, 8, 4])
            cube([wall + 2, 10, 4]);

        // USB-C Charging Port Cutout (TP4056)
        translate([L/2 - 5, -0.5, 4])
            cube([10, wall + 1, 4.5]);
    }
}

module top_lid() {
    translate([0, W + 12, 0])
    difference() {
        rounded_box(L, W, H_top, r_corner);
        translate([wall, wall, -0.5])
            rounded_box(L - 2*wall, W - 2*wall, H_top - wall + 0.5, r_corner - 1);

        // OLED 0.96" Display Window (27 x 19 mm active viewing area)
        translate([14, W/2 - 9.5, H_top - wall - 0.5])
            cube([27, 19, wall + 1]);

        // RGB LED Status Bar Slot
        translate([46, W/2 - 4, H_top - wall - 0.5])
            cube([5, 8, wall + 1]);

        // SOS Push Button Hole (6mm tactile switch, GPIO 33)
        translate([8, W/2, H_top - wall - 0.5])
            cylinder(r = 3.2, h = wall + 1);
    }
}

bottom_housing();
top_lid();
