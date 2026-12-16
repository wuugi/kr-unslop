# 한국어 AI 말투(AI slop) 패턴 카탈로그와 번역투 중첩

> 조사일 2026-12-14. 출처는 2025~2026년 한국어 자료 위주다. 예문 표기 규칙은 이렇다.
> - 「원문 예」: 출처에 실린 예문을 그대로 옮겼다.
> - 「작성 예」: 출처가 패턴만 제시해서 조사자가 만든 예시다. 탐지 규칙의 정규식 초안도 조사자가 제안한 것이다.
> 표기한 심각도(S1/S2/S3)는 im-not-ai 분류 체계를 따른다.
> S1은 한 번만 나와도 강한 신호, S2는 밀도(대개 한 문단에 3회 이상)로 판정, S3는 다른 패턴과 겹칠 때만 신호다.

## 1. 한국 사용자·언론·커뮤니티가 지적하는 AI 말투 표현 목록

### Takeaway
한국어 AI 티는 개별 단어보다 어미·조사·문장 구조에 더 많이 남는다. 번역투(~에 있어서, ~를 통해, 이중 피동), 대칭 대구(A가 아니라 B), 결산 상투구(결론적으로, 시사하는 바가 크다), 쉼표 과다, 같은 대상을 여러 단어로 바꿔 부르는 습관(elegant variation)이 가장 자주 지적된다. 가장 체계적인 공개 목록은 오픈소스 im-not-ai(10개 대분류, 약 86~95개 하위 패턴)다.

### Cited Findings

#### 1-A. 어휘(상투어)
- AI 상투어로 '살펴보았습니다', '시사하는 바가 큽니다', '~라고 볼 수 있습니다', '~라고 하겠습니다'가 꼽혔다. 「원문 예」 "결론적으로, 이는 현대 비즈니스에 시사하는 바가 매우 크다고 하겠습니다." — [AINOTE 브런치, 2026-10-09](https://brunch.co.kr/@ainote/147)
- im-not-ai D 계열(AI 특유 관용구, 기본 S1)은 다음과 같다. 이 중 D-4 hype 어휘는 근거가 약하다고 표시되어 있다. — [im-not-ai ai-tell-taxonomy.md](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
  - D-1 결산 표지: "결론적으로", "따라서", "이를 통해", "그러므로". 3회를 넘으면 1~2건만 남긴다.
  - D-2 의의·중요성 과장: "시사하는 바가 크다". 삭제하거나 구체적인 결론으로 바꾼다.
  - D-3 열거 도입 상투구: "크게 세 가지로 나눌 수 있다". 도입구를 삭제한다.
  - D-4 hype 어휘: 혁신적, 압도적, 파격적. 수치나 사실로 바꾼다.
  - D-5 의인화된 추상 주어 (S2)
  - D-6 결말 공식 "~할 때입니다" (S2)
  - D-7 변환 공식 "X에서 Y로" (S2)
  - D-8 분열문: "중요한 것은 X이다", "필요한 것은 X이다", "문제는 ~다" (S2)
  - D-9 "결국 ~로 이어진다" (S2)
  - D-10 도치 결산 "~하는 이유다" (S2)
  - D-11 결말부의 막연한 시간어 "향후", "앞으로" (S2)
  - D-12 내용 없는 반론 문패 "과제도 남아 있다" (S2)
  - D-13 에세이 성찰 부사 "어쩌면", "비로소" (S2)
  - D-14 생성형 은유 남용 (S2)
- im-not-ai A-21~A-24도 상투 표현이다. "단순한 X를 넘어 Y", "~은 명확하다/분명하다", "발판·토대를 마련하다 / 지평을 열다", "더 이상 ~ 않다". — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
- 은유 낱말 사례로 "떠받치고 있습니다", "조용히 삼켜지고 있습니다"가 있고, 단순 동사를 피하는 사례로 "기능합니다"가 있다. 자리 은유("첫 자리", "세 번째 자리", "이 자리를")와 "두 축으로"는 검사기를 빠져나간 사례로 기록됐다. — [디지털마케터 인사이트, 2026](https://www.digitalmarketer.co.kr/insights/claude-load-bearing-vocabulary-github-pr)
- 단골 도입부는 "오늘날 빠르게 변화하는 디지털 환경에서"다. — [braindetox, 2026-05-31](https://braindetox.kr/posts/ai_smells_detecting_ai_writing_2026.html)
- 전환어로 "결론적으로", "요컨대", "다시 말해", "게다가", "더 나아가", "또한", "한편"을 거의 모든 문장 앞에 붙인다. — [braindetox](https://braindetox.kr/posts/ai_smells_detecting_ai_writing_2026.html)
- 원문 앞부분에 쓰는 말과 다른 한자어를 쓰거나, 쉬운 고유어로 충분한 자리에 딱딱한 한자어를 쓴다. — [braindetox](https://braindetox.kr/posts/ai_smells_detecting_ai_writing_2026.html)
- 범용 정책동사 "확대·강화·개선·설계"로 수렴한다(F-7, S2). 구체적인 행위 동사로 풀어 쓴다. — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)

#### 1-B. 어미/종결
- 이중 피동 종결로 "발생되어진다고 볼 수 있는 상황입니다", "생각되어집니다", "보여집니다"가 있다. — [AINOTE 브런치](https://brunch.co.kr/@ainote/147)
- im-not-ai의 형식명사 계열(I, 모두 S2)은 다음과 같다. — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
  - I-1 "~것이다" 종결: 3회 이상 연속될 때만 일부를 "~다"로 바꾼다.
  - I-3 "~다는 것이다 / ~다는 뜻이다" 결말
  - I-4 당위 결말 "~해야 한다"
  - I-5 "~이 필요하다"
  - I-7 출처 없는 "~다는 분석이다"
- 완곡 계열(G, S2)은 다음과 같다. 단정으로 바꾸지 말고, 유보 강도를 유지한 채 형태만 변주하라고 명시한다. — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
  - G-1 "~로 보인다" 반복
  - G-2 이중 완곡 "~할 수 있을 것으로 보인다"
  - A-10 "~할 수 있다" 4회 이상
- 리듬 계열은 다음과 같다. — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
  - E-2 같은 종결어미 반복, 진행형 "~고 있다"의 자동 사용
  - E-7 해라·해요·합쇼체 혼재
  - A-20 피동 진행 "~되고 있다/~지고 있다" 밀집
- 실무 교정자는 기계로 표시할 다섯 패턴을 꼽았다. 기준 없는 순위, 동사 없는 명사 나열, 가운뎃점 나열, 같은 어미 연속, 합니다체와 해요체 혼용이다. — [AINOTE 브런치 275](https://brunch.co.kr/@ainote/275)
- 존댓말이 어색하다. 격식체와 비격식체가 한 문단에 섞이거나, 맥락에 맞지 않게 공손하다. — [braindetox](https://braindetox.kr/posts/ai_smells_detecting_ai_writing_2026.html)

#### 1-C. 문장 구조
- 대칭 강박의 대구가 있다. 「원문 예」 "기술이 아니라 방식이다. 속도가 아니라 방향이다." 한 문단에서 같은 구조가 세 번 이상 반복되기도 한다. — [AINOTE 브런치](https://brunch.co.kr/@ainote/147)
- C-8 대칭 대구("A인가, B인가", "A가 아니라 B", "~것이 아니라")는 2회 이상이면 S1이다. 하나만 살리고, 대구를 모두 없애거나 새로 넣지는 않는다. — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
- 부정 대구 교정 사례 — [디지털마케터](https://www.digitalmarketer.co.kr/insights/claude-load-bearing-vocabulary-github-pr)
  - 「원문 예」 원문: "이 프로그램은 단순한 교육이 아니라 성장을 위한 새로운 기반입니다. 결론적으로, 참여자의 역량을 한 단계 끌어올립니다."
  - 「원문 예」 교정문: "독서 모임은 10월 12일 오후 2시 도서관 2층에서 열립니다. 책 한 권을 준비해 주세요."
  - 교정 과정에서 모델이 원자료에 없던 "무료 참여"를 지어냈다는 경고도 함께 실렸다.
- elegant variation은 같은 대상을 표와 본문에서 다른 단어로 부르는 습관이다. 한국어 독자는 용어가 바뀌면 뜻이 달라졌다고 의심한다. — [LinkedIn 게시글 'AI 티 나는 한국어 글…elegant variation'](https://kr.linkedin.com/in/adam-junsuk-lee) (게시글 원문은 확인하지 못했고 검색 스니펫만 근거다)
- 양시론은 "한편으로는 A, 다른 한편으로는 B"로 진행하다 "균형이 중요하다"로 착지한다. — [braindetox](https://braindetox.kr/posts/ai_smells_detecting_ai_writing_2026.html)
- 주어 과잉: "우리는", "당신은"을 영어식으로 매번 붙인다. — [braindetox](https://braindetox.kr/posts/ai_smells_detecting_ai_writing_2026.html)
- 구조 계열(C)은 다음과 같다. — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
  - C-4 문단 첫 문장 요약 공식
  - C-7 문두 "먼저-반면-결국" 3단 공식
  - C-1 기계적인 첫째·둘째·셋째
  - E-1, E-3 문장 길이·문단 길이 균일 (모든 문단 3~4문장, 100자 이상 장문 없음)
  - E-4 단문 일변도
- 접속사 계열(H)은 다음과 같다. — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
  - H-1 문두 "또한/따라서/즉"이 한 문단에 3회 이상
  - H-2 "하지만"과 "그러나" 혼용
  - H-3 "이는 ~", "이 점에서" 메타 진입 반복
  - H-4 인과 관계에 "즉"을 쓰는 오용
- 자기소개서의 AI 티: '상황-행동-결과' 틀을 반복하고, 소재만 바꾼 비슷한 문장이 이어진다. — [잡플래닛](https://www.jobplanet.co.kr/contents/news-8433)

#### 1-D. 서식 (이모지, 볼드, 대시, 콜론 제목, 불릿)
- 시각 장식 계열(J, S2)은 다음과 같다. — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
  - J-1 문장마다 볼드
  - J-2 따옴표 강조 5회 초과
  - J-3 장식 대시(—) 반복
  - J-4 괄호 부연 과다
- 구조 서식 계열은 다음과 같다. — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
  - C-5 이모지 남발 (S1). 에세이·리포트에서는 모두 제거한다.
  - C-2 3개 이상 연속 불릿 블록
  - C-3 도식적 헤딩 "도입·본론·결론"
  - C-6 헤딩 아래 안내 요약문
  - C-9 "1) 2) 3)"
  - C-10 콜론 부제 헤딩 "X: Y"
  - C-13 서술 종결 단언형 소제목
- 불릿 남용: 항목이 한 문장도 안 되면 정리가 아니라 줄글을 잘게 부순 것이다. — [braindetox](https://braindetox.kr/posts/ai_smells_detecting_ai_writing_2026.html). 이 글은 이모지와 대시를 패턴으로 다루지 않는다.
- em dash 사용량은 2024년 초 만 단어당 0.2회에서 2026년 중반 123회로 늘었다. 다만 AI 묶음 안팎의 빈도 배수가 5.08배에 그쳐 판별력은 약하다고 평가됐다. 이 수치는 영어 PR 설명문 기준이다. — [디지털마케터](https://www.digitalmarketer.co.kr/insights/claude-load-bearing-vocabulary-github-pr)
- '친근하게'만 지시하면 이모티콘이 넘치고 "여러분 안녕하세용~!" 같은 오버스러운 말투가 나온다. — 검색 스니펫 [foxcg](https://foxcg.com/chatgpt-blog-writing/) 원문은 확인하지 못했다.

#### 1-E. 과장·감탄·아첨
- GPT 아첨 말투는 '아첨멘트', '챗GPT 어화둥둥체', '갸륵체'로 불린다. 「원문 예」 "와… 너 정말, 핵심을 찔렀어." 2025년 GPT-4o 아첨 문제 이후 밈이 됐다. — [위픽레터](https://letter.wepick.kr/post/23702) (검색 스니펫 기준)
- 과잉 칭찬 「원문 예」 "너는 상위 1% 사용자야". 근거 없는 칭찬은 삭제한다. — [디지털마케터](https://www.digitalmarketer.co.kr/insights/claude-load-bearing-vocabulary-github-pr)
- 정도부사 "매우", "정말"을 남용한다(F-1). 동의어 이중 수식(F-2)도 있다. — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
- 과잉 친절과 설레발: 묻지 않은 것을 해 주겠다고 나선다. 경험에서 나온 단어가 없다. 「원문 예」 AI가 쓴 "시대의 물살을 기록하는 사람"을 어디서 본 듯한 문장의 예로 들었다. — [박창선 브런치, 2026-06-08](https://brunch.co.kr/@roysday/866)

#### 1-F. 맺음말/요약 습관
- 형식적 마무리: 목록 뒤에 요약 문장을 붙여 닫는다. 「원문 예」 "이처럼 다양한 방법을 통해 우리는 더 나은 결과를 얻을 수 있습니다". 대안은 마지막 항목에서 끝내거나 자기 입장으로 마무리하는 것이다. — [braindetox](https://braindetox.kr/posts/ai_smells_detecting_ai_writing_2026.html)
- 맺음말 상투구 "결론적으로", "종합하면"이 있다. 결론 선언 "근본 원인은 ~였습니다"는 자주 고친 패턴으로 기록됐다. — [디지털마케터](https://www.digitalmarketer.co.kr/insights/claude-load-bearing-vocabulary-github-pr)
- 결말 공식으로 D-6 "~할 때입니다", D-11 "향후/앞으로", D-12 "과제도 남아 있다"가 있다. — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)

### Inferences
- 탐지 규칙을 만들 때 고려할 점이다. 정규식 초안은 조사자가 제안한 것이다.
  - 종결 정규식: `(되어|어)지(다|ㄴ다|고|ㅂ니다)`(이중 피동), `시사하는 바가 (크|매우 크)`, `라고 (할|볼) 수 있(다|습니다)`, `할 때(이다|입니다)$`, `하는 이유(다|입니다)$`, `다는 (것|뜻)이(다|에요|입니다)$`
  - 문두 정규식: `^(결론적으로|요컨대|종합하면|또한|따라서|나아가|더 나아가|즉),?`
  - 대구 정규식: `(이|가) 아니라 .{1,20}(이다|입니다)`를 문단 단위로 세어 2회 이상이면 경고
- 사람도 흔히 쓰는 표현이 많다(~에 대해, ~를 통해, ~것이다). im-not-ai처럼 단일 출현이 아니라 문단 밀도(3회 이상)로 판정해야 오탐이 줄어든다.
- 과업이 예로 든 "~에 대해 알아보겠습니다", "함께 ~해 보세요", "중요한 역할을 합니다", "~하는 것이 중요합니다", "다양한"은 im-not-ai의 범주에 들어간다. D-3 열거 도입, D-8 분열문, F-1/F-7 범용 어휘가 각각 대응한다. 다만 이 정확한 문자열을 목록으로 명시한 출처는 이번 조사에서 찾지 못했다(Gaps 참고).

### Gaps
- "~에 대해 알아보겠습니다", "함께 ~해 보세요", "중요한 역할을 합니다", "핵심은 ~입니다", "다양한"을 문자열 그대로 AI 말투로 지목한 언론·커뮤니티 원문은 찾지 못했다. 디시·더쿠·X 사례도 직접 확인하지 못했다. 체감상 흔한 패턴이지만 출처 없이는 단정할 수 없다.
- im-not-ai의 lexicon.json(어휘 사전)과 rewriting-playbook.md는 열람하지 못했다. 구체적인 어휘 목록이 필요하면 직접 열람해야 한다.
- 모델별(ChatGPT·Claude·Gemini) 한국어 말투 차이를 정량 비교한 자료는 없었다. 영어 PR 기준 Claude 어휘(plainly, quietly, load-bearing)만 확인했다.

## 2. 번역투 연구 (~에 의해, ~을 가지다, ~로부터, ~에 있어서, 이중피동, ~적, 것이다)

### Takeaway
AI 한국어의 상당 부분은 전통적인 영어 번역투 목록과 겹친다. im-not-ai A 계열 24개 패턴이 이를 정리하고 있으며, 그중 '~에 있어서', '가지고 있다', 이중 피동, 선행 대상 없는 대명사가 S1이다. 국립국어원은 일부 '가지다' 구문(간담회를 가지다 등)을 번역투로 보지 않는다는 2차 인용이 있으므로, 일괄 금지보다 밀도로 판정해야 한다.

### Cited Findings
- 번역투 사례 — [AINOTE 브런치](https://brunch.co.kr/@ainote/147)
  - 대명사 직역: '그는 그의 손을 들어', '그것은 우리에게'
  - '~에 있어서'와 '~를 통해' 「원문 예」
    - 원문: "이에 있어서 중요한 점은 AI 기술을 통해 효율을 높일 수 있다는 것입니다"
    - 수정: "여기서 중요한 건 AI로 효율을 높일 수 있다는 점입니다"
  - 수정 예문은 검색 요약에서 재인용했다.
- im-not-ai A 계열(번역투) 처방 요약 — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
  - A-1 "~에 대해(서)" (S1, 밀집 문단에만 적용): 목적격 조사로 바로 잇는다.
    - 「작성 예」 "이 문제에 대해 논의했다"는 "이 문제를 논의했다"로 고친다.
  - A-2 "~를 통해" (S2): "~로", "~해서"로 바꾼다.
  - A-3 "~에 있어(서)" (S1): "~에서", "~을 볼 때"로 바꾼다.
  - A-5 "~와 관련하여" (S2): "~에", "~의"로 바꾼다.
  - A-6 "~에 기반하여/바탕으로" (S2): "~로", "~을 보고"로 바꾼다.
  - A-7 "가지고 있다"와 have/make/take/give 직역 (S1): 형용사·동사나 이중주어 구문으로 바꾼다.
    - 「작성 예」 "큰 장점을 가지고 있다"는 "장점이 크다"로 고친다.
  - A-8 이중 피동 "~되어진다" (S1): 능동형이나 단일 피동으로 바꾼다.
  - A-9 "~에 의해" 피동 (S2): 행위자를 주어로 되돌린다.
    - 「작성 예」 "위원회에 의해 결정되었다"는 "위원회가 결정했다"로 고친다.
  - A-11 "~을 위해" 목적절: "~려고", "~도록"으로 바꾼다.
  - A-12 "만들어지다/이루어지다": 능동 동사로 바꾼다.
  - A-14 평문 "그리고" 연결: 연결어미로 압축한다.
  - A-15 추상 주어와 만능 동사(보여준다, 제공한다): 행위자를 주어로 쓴다.
  - A-16 선행 대상 없는 대명사 "그/그녀/그것" (S1)
  - A-18 관형구 3중 이상 좌향 중첩 (S2)
  - A-19 이중 조사 "~에서의", "~으로부터의", "~에로의" (S2): 단순한 "~의"는 대상이 아니다.
  - A-20 "~되고 있다" 밀집
  - A-17 무정물에 붙은 '-들'은 외부 검증에서 양성 0건이라 보류(hold)됐다.
- 명사화 접미사 계열 — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
  - F-4 -성, -적, -화 누적: 한 문서에 12회를 넘으면 강화한다.
  - F-5 "~적 N" 추상 체인 3회 이상: 풀어 쓴다.
  - I-1 "것이다"와 I-2 "점·바·수·데" 반복
- 국립국어원은 '국적을 가지다', '간담회를 가지다', '기자 회견을 가지다'를 번역투로 보지 않는다고 인용됐다. 해당 페이지는 이를 "틀린 표현은 아니지만 좋은 표현이라고 볼 수는 없다"고 해석한다. 2차 자료이므로 원문 확인이 필요하다. — [위키독스 165392](https://wikidocs.net/165392) (검색 요약 기준, 본문 접근 시 403)
- 국립국어원 『새국어생활』 2012년 봄호는 특집 '번역과 국어'에서 영한·일한·중한 번역투 문장을 다뤘다. — [국립국어원 새국어생활 22-1](https://www.korean.go.kr/nkview/nklife/2012_1/22_0105.pdf). PDF 본문은 압축 스트림이라 추출하지 못했다.
- 이희재 『번역의 탄생』(교양인, 초판 2009-02-10, 전자책 2024-01-05)은 일본어·영어 번역투 때문에 우리말의 개성이 바랬다는 문제의식을 다룬 책이다. — [교보 eBook](https://ebook-product.kyobobook.co.kr/dig/epd/ebook/E000005779839), [왓챠피디아 책 소개](https://pedia.watcha.com/ko/contents/b42qqVR/book_description)
- 한국어 AI 글의 어색함이 영어 중심 학습에서 온 번역투라는 설명은 "그럴듯한 설명"일 뿐 입증된 원인은 아니라고 원문이 명시했다. — [AINOTE 브런치](https://brunch.co.kr/@ainote/147)

### Inferences
- 번역투 정규식 후보(조사자 제안): `에 있어(서)?`, `에 의(해|하여)`, `(을|를) 가지고 있`, `(으)?로부터(의)?`, `에서의`, `에로의`, `되어지`, `(하|되)는 중에 있`, `에 다름 아니`, `(을|를) 통(해|하여)`, `와|과 관련(하여|된)`
- '~적'은 단어 하나로는 판정하기 어렵다. 문장당 2개 이상이거나 "~적 ~적" 연쇄일 때만 잡는 편이 안전하다.
- '~하는 중에 있다', '~에 다름 아니다'(일본어 번역투)는 im-not-ai 목록에 명시돼 있지 않다. 전통 번역투 목록에서 보강할 후보다.

### Gaps
- 이수열·이희재 저서와 국립국어원 자료의 구체 예문(원문/수정문 쌍)은 본문에 접근하지 못해 인용하지 못했다. PDF 텍스트 추출이 실패했다(Python이 없는 환경).
- '~하는 중에 있다', '~로부터'에 대한 1차 출처 예문을 확보하지 못했다.

## 3. 한국어 AI 탐지/휴머나이저 서비스와 연구 논문이 제시한 특징

### Takeaway
학술적으로 가장 강한 한국어 신호는 단어가 아니라 구두점이다. KatFish(ACL 2025)에 따르면 LLM은 쉼표를 훨씬 많이, 더 뒤쪽에, 특히 연결어미와 접속부사 뒤에 찍는다. 이 쉼표 특징만으로 에세이 AUC가 94.88이었다. 상용 탐지기(무하유 GPT킬러)는 문단 단위 확률과 퍼플렉서티 방식이라 규칙 기반 패턴을 공개하지 않는다.

### Cited Findings
- KatFish 연구 — [arXiv 2503.00032v4](https://arxiv.org/html/2503.00032v4)
  - 데이터: 사람 글 470편과 LLM 글 1,624편. 장르는 에세이, 시, 논문 초록이다.
  - 쉼표가 들어간 문장 비율(사람 대 LLM): 에세이 26.31% 대 61.03%, 시 27.01% 대 42.90%, 초록 47.48% 대 65.21%
  - 연결어미 뒤 쉼표(사람 대 LLM): 에세이 4.10% 대 19.83%, 초록 13.27% 대 28.01%
  - LLM은 "그러나, 그런데, 그러므로," 같은 접속부사 뒤에 쉼표를 찍는다. 영어 구두점 습관의 전이로 해석된다.
  - LLM은 띄어쓰기를 규칙대로 엄격하게 지킨다. 의존명사 띄어쓰기 비율의 표준편차가 0.02였다. 사람은 띄어쓰기를 더 자주 빠뜨린다.
  - 사람 에세이는 품사 n-gram 다양성이 더 높다.
  - 미지의 LLM에 대한 쉼표 특징 AUC: 에세이 94.88, 시 73.10, 초록 75.62
- im-not-ai는 KatFish를 규칙으로 옮겼다. — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
  - C-11 연결어미(-고, -지만, -면서) 뒤 쉼표 (S1): 윤문 후 쉼표가 늘면 실패로 본다.
  - C-12 문장의 50% 이상에 쉼표 (S2)
  - E-5 쉼표로 끊긴 절의 평균이 7어절 초과 (S2)
  - E-6 쉼표 전후 품사 다양성 과다 (S2)
- im-not-ai 일반 정보 — [im-not-ai GitHub](https://github.com/epoko77-ai/im-not-ai), [PyTorch KR 소개](https://discuss.pytorch.kr/t/im-not-ai-ai-claude-code/10666)
  - 10개 대분류: A 번역투, B 영어 과다, C 구조, D 관용구, E 리듬, F 수식, G 완곡, H 접속사, I 형식명사, J 시각 장식
  - 사실·수치·고유명사·인용은 보존하고 탐지된 구간만 고친다. 라이선스는 MIT다.
  - 패턴 수는 자료마다 다르다(40+, 70, 85, 86, 약 95). 버전에 따라 늘어난 것으로 보인다.
- B 계열(영어 인용·용어 과다) — [im-not-ai taxonomy](https://raw.githubusercontent.com/epoko77-ai/im-not-ai/main/skills/humanize-korean/references/ai-tell-taxonomy.md)
  - B-1 괄호 영어 병기 반복: 첫 등장에만 병기한다.
  - B-2 광고성 영어 buzzword
  - B-3 영어 인용문을 그대로 삽입
  - B-4 "~라고 알려진", "~로 일컬어지는"
- 휴머나이저의 한계 실험 — [AINOTE 브런치 275](https://brunch.co.kr/@ainote/275)
  - im-not-ai, stop-slop-ko, slop-rewrite를 저자 교정 22건에 적용했다. 어느 것도 저자 교정 방향으로 가까워지지 않았다(기준 유사도 0.821, 변화 -0.007~-0.013).
  - 저자가 실제로 고친 방향은 독자 맥락에 달린 것이었다. 주어를 독자 이름으로 바꾸고, 순위에 기준 지표를 달고, 내부 용어를 상대의 업무 용어로 바꾸고, 약속의 크기를 줄였다.
- 무하유 GPT킬러: 한국어 자연어 이해 모델이 문단 단위로 챗GPT 작성 확률을 계산한다. 비교 기반은 카피킬러가 축적한 사람 글 데이터다. 정확도 수치(98% 등)는 회사 주장이며 독립적으로 검증되지 않았다. — [ITWorld](https://www.itworld.co.kr/article/3548967/), [바이라인네트워크 인터뷰 2025-03](https://byline.network/2025/03/10-440/), [아시아경제 2025-08-21](https://view.asiae.co.kr/article/2025082108331238921)
- 정형화된 전문 문서나 비원어민 글에서 오탐이 늘 수 있다는 지적이 있다. — [링커리어 커뮤니티](https://community.linkareer.com/community/6581087) (커뮤니티 글, 신뢰도 낮음)
- 사람이 일본어 AI 글을 맞힌 비율은 31.5%, 문체 통계 기법은 99.8%였다(PLOS ONE, 2025-10). — [디지털마케터 재인용](https://www.digitalmarketer.co.kr/insights/claude-load-bearing-vocabulary-github-pr)

### Inferences
- 정규식 탐지에서 가장 값싸고 강한 규칙은 쉼표 두 가지다.
  - `(고|지만|면서|며|는데|어서|아서|니까),\s` 형태의 연결어미 뒤 쉼표
  - `^(그러나|그런데|그러므로|따라서|또한|하지만|즉),` 형태의 문두 접속부사 뒤 쉼표
- "띄어쓰기가 너무 완벽함"은 신호이지만, 규칙으로는 역으로만 쓸 수 있다. 오류가 없다는 사실을 탐지할 수는 없다.
- 문장 단위 규칙으로는 독자 맥락 문제를 잡지 못한다. 규칙 탐지기의 범위를 명시해야 한다.

### Gaps
- 카피킬러·GPT킬러의 특징 목록은 공개되지 않았다. 퍼플렉서티 설명은 커뮤니티 글에서 나온 것이다.
- KCI·RISS의 한국어 AI 텍스트 문체 논문(예: koreascience CFKO202306643317050)은 본문을 확인하지 못했다.

## 4. 영어 unslop 목록과의 대응, 한국어 고유 패턴, AI 이미지 속 한글

### Takeaway
영어 목록(Wikipedia "Signs of AI writing")의 상당수는 한국어에 직접 대응한다. 부정 대구, 3개 나열, serves as, 과잉 칭찬, 서식 남용, In conclusion이 그렇다. 한국어 고유 패턴은 다음과 같다.
- 조사·어미 층위: 이중 피동, 연결어미 뒤 쉼표, 경어법 혼재, "~것이다" 종결
- 한자어 명사화: -적, -성, -화
- 번역투 조사: ~에 있어서, ~에서의

AI 이미지 속 한글은 자모가 엉뚱하게 조합된 "글자처럼 보이는 형태"로 깨진다.

### Cited Findings
- 영어와 한국어의 대응 — [디지털마케터](https://www.digitalmarketer.co.kr/insights/claude-load-bearing-vocabulary-github-pr), 2026-11-27 위키백과 "Signs of AI writing" 기준

  | 영어 패턴 | 한국어 대응 |
  |---|---|
  | 부정 대구 | "단순한 A가 아니라 B" |
  | serves as / functions as | "기능합니다", "역할을 합니다" |
  | In conclusion | "결론적으로", "종합하면" |
  | 과잉 칭찬 | "너는 상위 1% 사용자야" |
  | 서식 남용 | 볼드, 이모지 불릿 |
  | 세 개씩 나열 | 세 개씩 나열 |
  | 시기별 유행어(delve, tapestry → leverage, foster) | 한국어 대응 어휘 미확인 |

- Claude 영어 어휘(PR 설명문 467,387건): plainly 34.3배, quietly 30.1배, nobody 29.2배, load-bearing 19.6배. 이 비중을 AI 작성 비율로 해석할 수는 없다고 원문이 명시했다. — [디지털마케터](https://www.digitalmarketer.co.kr/insights/claude-load-bearing-vocabulary-github-pr)
- 한국어 대응형으로 보이는 은유가 있다. "조용히 삼켜지고 있습니다"는 quietly, "떠받치고"는 load-bearing에 대응하는 것으로 보인다. — [디지털마케터](https://www.digitalmarketer.co.kr/insights/claude-load-bearing-vocabulary-github-pr) (대응 관계는 조사자 추론)
- GPT 계열 영어 글의 신호로 em dash 과다, 균일한 단락 길이, 낮은 어휘 다양성, "Certainly!" 같은 시작 표현이 꼽혔다. 모델 버전이 올라갈수록 덜 뚜렷해진다. — [howmanywords 블로그 2026-05-25](https://howmanywords.app/ko/블로그/ChatGPT문체특징) (검색 요약 기준)
- AI 이미지 속 한글 깨짐 — [seawolf 브런치 2026-07-26](https://brunch.co.kr/@seawolf/158)
  - "안녕하세요"를 요청하면 "안ㅐ기"처럼 정체불명의 자모 조합이 나온다. 배경과 그림은 정상인데 글자만 망가진다.
  - 원인은 라틴 문자 중심 학습이다. 모델이 조합형 문자를 정확히 쓰지 않고 "글자처럼 보이는 형태"를 그린다.
- 현재 ChatGPT 이미지 모델이 한국어 텍스트 출력이 가장 나은 편이라는 안내가 있다(업체 문서). 실무 권고는 글자 없이 이미지를 생성한 뒤 편집 툴로 한글을 얹는 것이다. — [carat 문서](https://carat.im/docs/ko/troubleshooting/carat-ai-agent/ai-image-korean-text-broken)
- NotebookLM 슬라이드와 챗GPT 이미지의 글자 수정 방법을 다룬 글이 있다. — [eunjongseong 브런치](https://brunch.co.kr/@eunjongseong/253) (본문 미확인)

### Inferences
- 영어 unslop 규칙을 그대로 번역하면 한국어의 핵심 신호를 놓친다. 연결어미 쉼표, 이중 피동, 경어법 혼재, "~에서의"가 그런 예다. 한국어 규칙셋은 어미·조사 단위 정규식이 중심이어야 한다.
- 이미지 속 한글은 텍스트 규칙이 아니라 OCR로 검사해야 한다. 완성형 음절이 아닌 낱자모(ㅐ, ㄱ 단독), 사전에 없는 음절 조합, 같은 슬라이드 안 철자 불일치를 플래그하는 방식이 가능하다(조사자 제안).

### Gaps
- AI 슬라이드·인포그래픽에 나오는 "무의미한 한국어 문구"(그럴듯하지만 뜻 없는 카피)를 체계적으로 다룬 자료는 찾지 못했다.
- 한국어판 "시기별 유행어"(영어 delve 대응) 빈도 연구는 없었다.
