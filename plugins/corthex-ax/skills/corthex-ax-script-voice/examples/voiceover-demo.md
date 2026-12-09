# Example: voice-over of the quote-to-order demo video (example engagement)

Five lines of narration over the 44.27 s source made a 50.8 s video. The voice is the one that reads the deck. A transcript of the narration was compared with the script (spaces and punctuation ignored, '열두' and '12' taken as equal) and matched. A version without the voice is kept too, for when the presenter speaks live.

Freezes (source times): 0.26 s at 28.8 s, 5.0 s at 39.8 s and 1.18 s at 44.27 s. The 39.8 s freeze holds the result screen (the purchase order) until the narration ends. The table keeps the Korean narration as spoken.

| 큐(원본 초) | 목소리판 시작~끝(초) | 해설 |
|---|---|---|
| 0.0 | 0.25~5.61 | 영업 담당자가 한 마디 합니다. 견적서 만들어 줘, 마진 20%. |
| 8.8 | 9.0~18.68 | AI가 먼저 묻습니다. 저장할 폴더와, 마진 20%를 원가에 더하는 걸로 볼지. 애매하면 짐작하지 않습니다. |
| 19.683 | 19.88~28.76 | 매출 견적서가 나왔습니다. 1억 920만 원, 부가세 포함 1억 2,012만 원. 원본 합계와도 맞습니다. |
| 28.85 | 29.31~33.55 | 계약됐다는 한 마디에, 같은 품목표로 발주서를 만듭니다. |
| 35.383 | 35.84~49.76 | 발주서에는 공급가 9,100만 원이 들어갑니다. 결제조건 60일이 양식 기본값 90일과 다르다는 것도 짚어 줍니다. 메일은 둘 다 임시보관함 초안까지만, 보내지 않았습니다. |

같은 방식으로 착수 안내 영상은 40.3초 → 45.5초, 검수 확인서 영상은 44.4초 → 48.3초가 됐다.

`audio_durations.py plan`에 이 다섯 줄의 길이를 넣으면 다음 줄과 겹치지 않는 최소 멈춤을 계산하고, 남는 길이는 영상 끝에서 붙잡는다(49.75초). 멈출 자리를 화면 내용에 맞춰 앞으로 옮기는 판단은 사람이 한다.
