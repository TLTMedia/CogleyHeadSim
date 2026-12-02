/**
 * Exhaustive ARKit 52 Blendshapes to Will Cogley Robot Head Servo Mapper
 * Systematically integrates all 52 Apple ARKit blendshapes into the 22 physical servo channels.
 * Directly corresponds to the hardware firmware limits in eyes.py, Brows.py, and MouthMaster.py.
 */

export const SERVO_CONFIG = {
    // 1. Eyes Gaze (Pitch & Yaw)
    LR:  { min: 40,  max: 140, neutral: 90, desc: "Eyes Left/Right (Yaw)" },
    UD:  { min: 60,  max: 140, neutral: 90, desc: "Eyes Up/Down (Pitch)" },

    // 2. Eyelids (4 Concentric Shells)
    TL:  { min: 90,  max: 160, neutral: 145, desc: "Top Left Eyelid (90=closed, 160=open)" },
    BL:  { min: 90,  max: 30,  neutral: 45,  desc: "Bottom Left Eyelid (90=closed, 30=open)" },
    TR:  { min: 90,  max: 30,  neutral: 45,  desc: "Top Right Eyelid (90=closed, 30=open)" },
    BR:  { min: 90,  max: 140, neutral: 125, desc: "Bottom Right Eyelid (90=closed, 140=open)" },

    // 3. Eyebrows (4 Mechanical Segments)
    LO:  { min: 60,  max: 120, neutral: 90, desc: "Left Outer Eyebrow" },
    LI:  { min: 60,  max: 120, neutral: 90, desc: "Left Inner Eyebrow" },
    RI:  { min: 60,  max: 120, neutral: 90, desc: "Right Inner Eyebrow" },
    RO:  { min: 60,  max: 120, neutral: 90, desc: "Right Outer Eyebrow" },

    // 4. Jaw (Dual Servo Pivot)
    JL:  { min: 90,  max: 50,  neutral: 90, desc: "Jaw Left (90=closed, 50=open)" },
    JR:  { min: 90,  max: 130, neutral: 90, desc: "Jaw Right (90=closed, 130=open)" },

    // 5. Lip Centers (Elevation & Depression)
    LUL: { min: 40,  max: 120, neutral: 90, desc: "Lip Upper Left (40=up, 110=down)" },
    LUR: { min: 60,  max: 140, neutral: 90, desc: "Lip Upper Right (140=up, 70=down)" },
    LLL: { min: 40,  max: 120, neutral: 90, desc: "Lip Lower Left (110=up, 55=down)" },
    LLR: { min: 60,  max: 120, neutral: 90, desc: "Lip Lower Right (60=up, 110=down)" },

    // 6. Lip Corners (Smile, Frown, Wide, Narrow)
    CUL: { min: 60,  max: 105, neutral: 90, desc: "Corner Upper Left (60=smile, 100=frown)" },
    CUR: { min: 70,  max: 110, neutral: 90, desc: "Corner Upper Right (105=smile, 75=frown)" },
    CLL: { min: 70,  max: 120, neutral: 90, desc: "Corner Lower Left (120=wide, 90=narrow)" },
    CLR: { min: 65,  max: 110, neutral: 90, desc: "Corner Lower Right (65=wide, 90=narrow)" },

    // 7. Tongue & Auxiliary / Cheeks
    TON: { min: 55,  max: 130, neutral: 90, desc: "Tongue (55=up/extended, 130=down/retracted)" },
    EXA: { min: 70,  max: 110, neutral: 90, desc: "Auxiliary / Cheek Puff" }
};

export class CogleyMapper {
    constructor() {
        this.currentAngles = {};
        for (const [key, cfg] of Object.entries(SERVO_CONFIG)) {
            this.currentAngles[key] = cfg.neutral;
        }
        // Micro-servo travel speed (~550 deg/s)
        this.slewRate = 550;
    }

    /**
     * Exhaustively maps an ARKit 52 dictionary to the 22 Cogley Head target servo angles
     * @param {Object} b ARKit 52 blendshape values [0.0 - 1.0]
     * @returns {Object} Target servo angles in degrees
     */
    mapARKitToServos(b = {}) {
        const get = (key) => (typeof b[key] === 'number' ? b[key] : 0.0);
        const targets = {};

        // ----------------------------------------------------
        // A. EYES GAZE (8 Blendshapes)
        // ----------------------------------------------------
        const lookLeft = get('eyeLookOutLeft') + get('eyeLookInRight');
        const lookRight = get('eyeLookInLeft') + get('eyeLookOutRight');
        const lookUp = (get('eyeLookUpLeft') + get('eyeLookUpRight')) * 0.5;
        const lookDown = (get('eyeLookDownLeft') + get('eyeLookDownRight')) * 0.5;

        const gazeX = Math.max(-1, Math.min(1, lookRight - lookLeft));
        const gazeY = Math.max(-1, Math.min(1, lookUp - lookDown));

        // LR: 90 neutral, 40 left, 140 right
        targets.LR = 90 + gazeX * 45;
        // UD: 90 neutral, 60 down, 135 up
        targets.UD = 90 + gazeY * 42;

        // ----------------------------------------------------
        // B. EYELIDS & BLINKING (6 Blendshapes)
        // ----------------------------------------------------
        const blinkL = get('eyeBlinkLeft');
        const blinkR = get('eyeBlinkRight');
        const squintL = get('eyeSquintLeft') + get('cheekSquintLeft') * 0.5;
        const squintR = get('eyeSquintRight') + get('cheekSquintRight') * 0.5;
        const wideL = get('eyeWideLeft');
        const wideR = get('eyeWideRight');

        // Net eyelid closure [0.0 = full open, 1.0 = full shut]
        const closeL = Math.max(0, Math.min(1, blinkL + squintL * 0.45 - wideL * 0.3));
        const closeR = Math.max(0, Math.min(1, blinkR + squintR * 0.45 - wideR * 0.3));

        // Base eyelid positions (from firmware limits)
        let tl = 150 - closeL * 60; // 150 open -> 90 closed
        let bl = 40  + closeL * 50; // 40 open -> 90 closed
        let tr = 40  + closeR * 50; // 40 open -> 90 closed
        let br = 135 - closeR * 45; // 135 open -> 90 closed

        // Firmware pitch-coupling: as eyes look up/down, eyelids follow naturally
        const udProgress = Math.max(0, Math.min(1, (targets.UD - 60) / (140 - 60)));
        tl -= (160 - 90) * 0.35 * (1 - udProgress);
        tr += (90 - 30)  * 0.35 * (1 - udProgress);
        bl += (90 - 30)  * 0.25 * udProgress;
        br -= (140 - 90) * 0.25 * udProgress;

        targets.TL = tl;
        targets.BL = bl;
        targets.TR = tr;
        targets.BR = br;

        // ----------------------------------------------------
        // C. EYEBROWS (5 Blendshapes + Sneer)
        // ----------------------------------------------------
        const browInnerUp = get('browInnerUp');
        const browDownL = get('browDownLeft') + get('noseSneerLeft') * 0.3;
        const browDownR = get('browDownRight') + get('noseSneerRight') * 0.3;
        const browOuterUpL = get('browOuterUpLeft');
        const browOuterUpR = get('browOuterUpRight');

        // Left Outer (LO), Left Inner (LI), Right Inner (RI), Right Outer (RO)
        // Surprised/Raised: LO=120, LI=60, RI=120, RO=60
        // Angry furrow:    LO=120, LI=100, RI=80, RO=60
        const lOuter = (browOuterUpL - browDownL);
        const rOuter = (browOuterUpR - browDownR);
        const lInner = (browInnerUp - browDownL);
        const rInner = (browInnerUp - browDownR);

        targets.LO = 90 + lOuter * 28;
        targets.LI = 90 - lInner * 28;
        targets.RI = 90 + rInner * 28;
        targets.RO = 90 - rOuter * 28;

        // ----------------------------------------------------
        // D. JAW OPENING & LATERAL SLIDE (4 Blendshapes)
        // ----------------------------------------------------
        const jawOpen = Math.max(get('jawOpen'), (get('mouthOpen') || 0) * 0.8) * (1.0 - get('mouthClose') * 0.9);
        const jawLateral = get('jawRight') - get('jawLeft');

        // JL: 90 closed -> 50 open
        // JR: 90 closed -> 130 open
        targets.JL = 90 - (jawOpen * 40) + (jawLateral * 8);
        targets.JR = 90 + (jawOpen * 40) + (jawLateral * 8);

        // ----------------------------------------------------
        // E. LIP CORNERS - SMILE, FROWN, WIDE, NARROW (12 Blendshapes)
        // ----------------------------------------------------
        const smileL = get('mouthSmileLeft') + get('mouthDimpleLeft') * 0.3;
        const smileR = get('mouthSmileRight') + get('mouthDimpleRight') * 0.3;
        const frownL = get('mouthFrownLeft') + get('mouthPressLeft') * 0.4;
        const frownR = get('mouthFrownRight') + get('mouthPressRight') * 0.4;
        const stretchL = get('mouthStretchLeft');
        const stretchR = get('mouthStretchRight');
        const pucker = get('mouthPucker');
        const funnel = get('mouthFunnel');
        const mouthLateral = get('mouthRight') - get('mouthLeft');

        // Corner Upper: CUL (60 smile, 100 frown), CUR (105 smile, 75 frown)
        const netCornerL = (smileL - frownL) + (mouthLateral * 0.25);
        const netCornerR = (smileR - frownR) + (mouthLateral * 0.25);

        targets.CUL = 90 - netCornerL * 30;
        targets.CUR = 90 + netCornerR * 30;

        // Corner Lower: CLL (120 wide, 90 narrow), CLR (65 wide, 90 narrow)
        const widthFactor = ((stretchL + stretchR) * 0.5 + (smileL + smileR) * 0.4) - (pucker * 0.8) - (funnel * 0.4);
        targets.CLL = 90 + widthFactor * 28;
        targets.CLR = 90 - widthFactor * 28;

        // ----------------------------------------------------
        // F. UPPER & LOWER LIPS (8 Blendshapes)
        // ----------------------------------------------------
        const upperUpL = get('mouthUpperUpLeft') + get('noseSneerLeft') * 0.5 + get('mouthShrugUpper') * 0.3 - get('mouthRollUpper') * 0.4;
        const upperUpR = get('mouthUpperUpRight') + get('noseSneerRight') * 0.5 + get('mouthShrugUpper') * 0.3 - get('mouthRollUpper') * 0.4;
        const lowerDownL = get('mouthLowerDownLeft') + get('mouthShrugLower') * 0.3 - get('mouthRollLower') * 0.4;
        const lowerDownR = get('mouthLowerDownRight') + get('mouthShrugLower') * 0.3 - get('mouthRollLower') * 0.4;

        // LUL, LUR (40 up, 110 down)
        targets.LUL = 90 - (upperUpL * 45) + (lowerDownL * 15);
        targets.LUR = 90 + (upperUpR * 45) - (lowerDownR * 15);

        // LLL, LLR (110 up, 55 down)
        targets.LLL = 90 + (lowerDownL * 40) - (upperUpL * 15);
        targets.LLR = 90 - (lowerDownR * 40) + (upperUpR * 15);

        // ----------------------------------------------------
        // G. TONGUE (1 Blendshape)
        // ----------------------------------------------------
        const tongueOut = get('tongueOut');
        // TON: 90 neutral -> 55 extended up, 130 retracted down
        targets.TON = 90 - tongueOut * 35;

        // ----------------------------------------------------
        // H. AUXILIARY / CHEEKS (2 Blendshapes)
        // ----------------------------------------------------
        const cheekPuff = get('cheekPuff');
        targets.EXA = 90 + cheekPuff * 20;

        // ----------------------------------------------------
        // Clamp all 22 servos strictly to their hardware limits
        // ----------------------------------------------------
        for (const [key, cfg] of Object.entries(SERVO_CONFIG)) {
            const minA = Math.min(cfg.min, cfg.max);
            const maxA = Math.max(cfg.min, cfg.max);
            targets[key] = Math.max(minA, Math.min(maxA, targets[key]));
        }

        return targets;
    }

    /**
     * Updates internal servo angles using delta time and velocity slew-rate limiting
     * Simulates physical servo gear transit inertia
     */
    update(targetAngles, dt = 0.016) {
        const maxStep = this.slewRate * dt;
        for (const [key, target] of Object.entries(targetAngles)) {
            const current = this.currentAngles[key] ?? target;
            const diff = target - current;
            if (Math.abs(diff) <= maxStep) {
                this.currentAngles[key] = target;
            } else {
                this.currentAngles[key] = current + Math.sign(diff) * maxStep;
            }
        }
        return { ...this.currentAngles };
    }
}
