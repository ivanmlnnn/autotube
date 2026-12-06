# IVTECH Blender 3D renderer

This is the first native 3D renderer milestone for AUTOTUBE. It uses Blender's local Python API (bpy) to create an original vertical 3D scene with two consistent stickman characters, a simple environment, camera, lighting, and keyframed body motion. It exports H.264 MP4 directly from Blender.

## Build the Blender-capable worker image

From this directory:

    docker build -f Dockerfile.blender -t ivtech-autotube-blender .

## Run a local render

If Blender is installed locally:

    blender -b --python app/blender_scene.py -- --output /tmp/ivtech-demo.mp4 --duration 12 --title "The Lost Key" --fps 24

The initial scene is a technical proof of the native 3D pipeline, not the finished visual target. It currently has basic procedural stickman geometry and looping gestures. It does not yet include dialogue-driven acting, detailed environments, per-shot story blocking, lip-sync, narration mixing, or the user's complete reference style.

## Integration status

- Blender scene generator: implemented.
- Dedicated container image with Blender: implemented.
- API job endpoint and dashboard render integration: not yet connected.
- Automated Blender render test in CI: not yet enabled; CI's standard image does not install Blender.
- Production worker deployment: not available yet.

Do not label the 3D pipeline production-ready until an integration test renders a real MP4 in the worker and validates the artifact.
