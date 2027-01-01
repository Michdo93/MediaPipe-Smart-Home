#!/usr/bin/env bash
# Testmaterial für die Beispiele ohne Kamera nach testdaten/ laden (Kapitel 3).
#  - rps: Handfotos (rps_data_sample) (Stein, Papier, Schere, keine Geste) aus dem
#    MediaPipe-Model-Maker-Tutorial (Kapitel 6–10)
#  - vtest.avi: Fußgänger-Video aus den OpenCV-Beispielen (Kapitel 16, 17, 19)
#  - samples/: Fotos und zwei kurze Videos aus google-ai-edge/mediapipe-samples
#    (Apache 2.0) für Gesichter, Posen und Gesten (ab Kapitel 9)
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p testdaten
if [ ! -d testdaten/rps ]; then
  curl -fsSL -o testdaten/rps_data_sample.zip \
    https://storage.googleapis.com/mediapipe-tasks/gesture_recognizer/rps_data_sample.zip
  (cd testdaten && unzip -q rps_data_sample.zip && mv rps_data_sample rps \
     && rm rps_data_sample.zip)
fi
[ -s testdaten/vtest.avi ] || curl -fsSL -o testdaten/vtest.avi \
  https://raw.githubusercontent.com/opencv/opencv/4.x/samples/data/vtest.avi

# mediapipe-samples, fester Stand
MPS=https://raw.githubusercontent.com/google-ai-edge/mediapipe-samples/7046a547830ca51d9a94cee1cf712e65639737b3/examples
mkdir -p testdaten/samples
while read -r name pfad; do
  [ -s "testdaten/samples/$name" ] || curl -fsSL -o "testdaten/samples/$name" "$MPS/$pfad"
done <<'LISTE'
business_portrait.jpg  face_detector/ios/FaceDetector/images/business_portrait.jpg
framed_face.jpg        face_detector/ios/FaceDetector/images/framed_face.jpg
portrait_smile.jpg     face_landmarker/ios/FaceLandmarker/images/portrait_smile.jpg
studio_portrait.jpg    face_landmarker/ios/FaceLandmarker/images/studio_portrait.jpg
sample_face.png        face_landmarker/android/app/src/main/assets/sample_face.png
pointing_up.jpg        holistic_landmarker/ios/HolisticLandmarker/images/pointing_up.jpg
pose.jpg               holistic_landmarker/ios/HolisticLandmarker/images/pose.jpg
seated_stretch.jpg     pose_landmarker/ios/PoseLandmarker/images/seated_stretch.jpg
walking_pair.jpg       pose_landmarker/ios/PoseLandmarker/images/walking_pair.jpg
warrior_pose.jpg       pose_landmarker/ios/PoseLandmarker/images/warrior_pose.jpg
hand_video.mp4         hand_landmarker/android/app/src/androidTest/assets/test_video.mp4
gesture_video.mp4      gesture_recognizer/android/app/src/androidTest/assets/test_video.mp4
LISTE
ls testdaten testdaten/samples
