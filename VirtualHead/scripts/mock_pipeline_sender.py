"""
Mock Pipeline Sender: Simulates Qwen-Omni / Audio2Expression Output
Streams synthetic ARKit 52 speech expressions and facial dynamics to the Cogley Virtual Head Hub.
Cycles through natural speech, smiling, frowning, surprised, and angry emotional states.
"""

import asyncio
import json
import math
import time
import websockets

SERVER_URI = "ws://localhost:8080"

async def stream_mock_expression():
    print(f"Connecting to Virtual Head Hub at {SERVER_URI}...")
    try:
        async with websockets.connect(SERVER_URI) as websocket:
            print("Connected! Streaming simulated speech & exhaustive facial expressions (30 FPS)...")
            start_time = time.time()
            next_blink = start_time + 2.5
            blink_end = 0.0

            while True:
                now = time.time()
                t = now - start_time

                # 1. Speech Cadence: Syllable jaw modulation (3-4 Hz)
                speech_jaw = max(0.0, math.sin(t * 7.5) * 0.55 + math.cos(t * 14.0) * 0.2)
                speech_funnel = max(0.0, math.cos(t * 3.8) * 0.4)
                speech_pucker = max(0.0, math.sin(t * 2.2) * 0.3)

                # 2. Emotional Cycle (every ~12 seconds)
                phase = (t % 16.0) / 16.0
                smile = 0.0
                frown = 0.0
                brows = 0.0
                lip_up = 0.0

                if phase < 0.25:
                    # Talking Happy / Smiling
                    smile = 0.75 + math.sin(t * 2.0) * 0.15
                    brows = 0.25
                elif phase < 0.50:
                    # Neutral Speech
                    smile = 0.0
                    frown = 0.0
                    brows = 0.05
                elif phase < 0.75:
                    # Concern / Frowning
                    frown = 0.70 + math.sin(t * 1.5) * 0.15
                    brows = -0.4
                else:
                    # Surprised & expressive
                    speech_jaw = max(speech_jaw, 0.65)
                    brows = 0.8
                    smile = 0.3

                # 3. Eye Blinking (natural periodic blinks)
                if now >= next_blink:
                    blink_end = now + 0.14
                    next_blink = now + 2.8 + (math.sin(t * 0.7) * 1.2)
                
                blink = 1.0 if now < blink_end else 0.0

                # 4. Gaze Saccades (smooth natural eye movement)
                gaze_x = math.sin(t * 0.9) * 0.45
                gaze_y = math.cos(t * 0.6) * 0.3

                # 5. Upper Lip snarl modulation
                if phase > 0.65 and phase < 0.75:
                    lip_up = 0.5

                packet = {
                    "type": "arkit52",
                    "timestamp": int(now * 1000),
                    "blendshapes": {
                        # Mouth Corners (Smile & Frown)
                        "mouthSmileLeft": smile,
                        "mouthSmileRight": smile,
                        "mouthFrownLeft": frown,
                        "mouthFrownRight": frown,
                        
                        # Jaw
                        "jawOpen": speech_jaw,
                        
                        # Shape / Width
                        "mouthFunnel": speech_funnel,
                        "mouthPucker": speech_pucker,
                        "mouthStretchLeft": smile * 0.3,
                        "mouthStretchRight": smile * 0.3,

                        # Lips
                        "mouthUpperUpLeft": lip_up,
                        "mouthUpperUpRight": lip_up,
                        "mouthLowerDownLeft": speech_jaw * 0.3,
                        "mouthLowerDownRight": speech_jaw * 0.3,

                        # Eyelids
                        "eyeBlinkLeft": blink,
                        "eyeBlinkRight": blink,
                        "eyeSquintLeft": smile * 0.25,
                        "eyeSquintRight": smile * 0.25,

                        # Gaze
                        "eyeLookInLeft": max(0.0, -gaze_x),
                        "eyeLookOutLeft": max(0.0, gaze_x),
                        "eyeLookInRight": max(0.0, gaze_x),
                        "eyeLookOutRight": max(0.0, -gaze_x),
                        "eyeLookUpLeft": max(0.0, gaze_y),
                        "eyeLookUpRight": max(0.0, gaze_y),
                        "eyeLookDownLeft": max(0.0, -gaze_y),
                        "eyeLookDownRight": max(0.0, -gaze_y),

                        # Brows
                        "browInnerUp": max(0.0, brows),
                        "browDownLeft": max(0.0, -brows),
                        "browDownRight": max(0.0, -brows),
                        "browOuterUpLeft": max(0.0, brows * 0.6),
                        "browOuterUpRight": max(0.0, brows * 0.6),

                        # Tongue
                        "tongueOut": 0.8 if (14.5 < (t % 16.0) < 15.5) else 0.0
                    }
                }

                await websocket.send(json.dumps(packet))
                await asyncio.sleep(1.0 / 30.0)

    except ConnectionRefusedError:
        print(f"Error: Could not connect to {SERVER_URI}. Ensure 'node server/server.js' is running!")
    except Exception as e:
        print(f"Stream error: {e}")

if __name__ == "__main__":
    asyncio.run(stream_mock_expression())
