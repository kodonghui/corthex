# 3D 시작 틀

[English](README.md)

구슬이 경사로를 굴러 눌림판에 닿으면 등이 켜진다. 구슬이 멈춘 뒤에도 등이 켜져 있다. 시각표는 30fps로 10초이며 결말은 2.8초 동안 보인다. Blender 5.3.1에서 확인했다. 상자 장면은 Workbench로, 완성 장면은 Cycles CPU로 그린다.

이 폴더에서 설치한 Blender로 실행한다.

```sh
python ../../scripts/timeline-check.py timeline.example.json
blender -b --factory-startup --python-exit-code 1 --python scene.py -- --timeline timeline.example.json --look blockout --range 0:300 --out blockout --layout blockout-layout.json --scale 25 --threads 8
blender -b --factory-startup --python-exit-code 1 --python scene.py -- --timeline timeline.example.json --look final --range 195:201 --out final --layout final-layout.json --threads 8
python ../../scripts/timeline-check.py --layout blockout-layout.json final-layout.json
ffmpeg -framerate 30 -start_number 1 -i blockout/%06d.png -c:v libx264 -pix_fmt yuv420p blockout.mp4
```

구간은 0부터 세며 끝 프레임을 뺀다. PNG 이름은 Blender 번호에 따라 `000001.png`부터 시작한다. 카메라 기록에는 실제 렌더링 배율을 적고, PNG로 그리지 않은 프레임까지 전부 평가한다. 장면 버전·겉모습·배율마다 결과 폴더를 둔다. 같은 명령을 다시 실행하면 크기가 맞고 온전한 PNG를 건너뛴다. 자세와 조명이 같은 프레임은 PNG를 하드 링크해서 재사용한다. 하드 링크를 쓸 수 없는 파일 시스템에서는 복사한다.

카메라·물체·기준점을 바꾸려면 `build_scene`을 고친다. `make_motion`은 시각표 프레임의 자세를 적용하고 화면에서 달라지는 값을 해시 가능한 튜플로 돌려주는 함수를 만든다. 두 겉모습은 카메라와 자세를 함께 쓴다. 재질이나 조명은 `apply_look`에서 바꾼다. 프레임을 바꿀 때도 장면은 메모리에 남는다. 글자와 소리는 최종 편집에서 더한다.

새로 그린 프레임마다 해상도·렌더링 시간·PNG 바이트를 `RENDER` JSON으로 기록한다. [render-estimate.py](../../scripts/render-estimate.py)에 넣어 예측한다. 같은 겉모습으로 배율을 두 가지 이상 시험하고 배율마다 새 결과 폴더를 쓴다. 서로 다른 프레임 수를 세고 PNG를 복사하는 파일 시스템에서는 추가 공간을 잡는다.
