import streamlit as st
import re

# --- [문항별 모범 답안] ---
MODEL_ANSWERS = {
    "q1": """[A수준 모범 답안] 소금은 우리 몸의 생명 활동을 위해 반드시 필요한 성분이지만, 건강을 잃지 않기 위해 권장량에 맞추어 적절하게 섭취해야 한다.""",
    "q2": """[A수준 반대 입장 모범 답안] 저는 '완전 무염식' 다이어트에 반대합니다. 물론 "나" 글에 나타나듯 과다 섭취하면 질병을 유발하므로 줄이려는 노력은 합당합니다. 하지만 "가" 글처럼 소금은 체액 유지 등 생명 활동에 필수적입니다. 따라서 아예 먹지 않으면 건강을 해치므로 적정량은 섭취해야 합니다.
(*참고: 완전 무염식에 대한 '찬성'은 제시문 [가]의 필수적 기능과 모순되므로 논리적 오류로 간주함)""",
    "q3": """[A수준 모범 답안] 친구야, 땀을 흘렸으니 빠져나간 나트륨 보충은 필요해. 하지만 넌 평소 짜게 먹는데 컵라면까지 다 먹으면 과다 섭취가 될 수 있어. 그러니까 라면 국물은 마시지 말고 건더기만 먹거나 우유를 같이 마시는 건 어때?"""
}

# --- [채점 함수 로직] ---
def grade_q1(answer):
    feedback = []
    score = 0
    
    # 1. 복문 구조 및 결론 방향 확인 ("소금은 ~지만, ~해야 한다")
    pattern = r"소금은.*?(지만|으나|는데).*?(해야|한다|바람직|중요|필요)"
    if re.search(pattern, answer):
        score += 1
        feedback.append("✅ 복문 구조 조건 충족 ('소금은 ~지만, ~해야 한다')")
    else:
        feedback.append("❌ 조건 미충족: '소금은 ~(이)지만, ~(해야) 한다.'의 복문 구조가 명확하지 않거나 결론이 누락되었습니다.")

    # 2. [가] 글 요약 (긍정/필수) - 의미 기반 허용
    if any(word in answer for word in ["생명", "유지", "필수", "필요", "삼투압", "소화액"]):
        score += 1
        feedback.append("✅ [가] 글의 긍정적 역할 요약 포함")
    else:
        feedback.append("❌ [가] 글의 긍정적 역할(생명 유지 등) 내용이 누락되었습니다.")

    # 3. [나] 글 요약 (부정/질병)
    if any(word in answer for word in ["질병", "해로움", "위험", "고혈압", "건강에 나쁘", "병"]):
        score += 1
        feedback.append("✅ [나] 글의 부정적 영향 요약 포함")
    else:
        feedback.append("❌ [나] 글의 부정적 영향(질병 유발 등) 내용이 누락되었습니다.")

    # 4. 결론 키워드 (적정량)
    if any(word in answer for word in ["적절", "적정", "권장", "알맞", "적당"]):
        score += 1
        feedback.append("✅ 종합적 결론 방향 충족 (적절한 섭취)")
    else:
        feedback.append("❌ '적정량 섭취'라는 종합적인 결론이 도출되지 않았습니다. (오개념 주의: 자신이 원래 먹던 양을 의미하는 모호한 표현은 오답 처리)")

    # 성취수준 판별
    level = "A" if score == 4 else ("C" if score >= 2 else "E")
    return level, feedback

def grade_q2(answer):
    feedback = []
    
    # 오개념 및 논리적 모순 방지: 찬성/반대 입장 명확화
    is_against = any(word in answer for word in ["반대", "동의하지", "부정적", "안 먹는 것은", "안 됨", "해로워"])
    is_for = any(word in answer for word in ["찬성", "동의해", "좋은", "해야 해"])
    
    if is_for and not is_against:
        return "E", ["❌ 논리적 모순 (오개념): '나' 글의 위험성만 극대화하여 무염식에 찬성하는 것은 '가' 글의 필수적 기능을 무시한 편향적 요약입니다."]
    elif is_against:
        feedback.append("✅ 명확한 입장 표명 (완전 무염식 반대)")
    else:
        feedback.append("⚠️ 입장이 명확히 드러나지 않았습니다.")

    # [가] 근거 활용
    has_pro_reason = any(word in answer for word in ["기능 유지", "체액", "신경", "필수", "꼭 필요", "생명"])
    # [나] 근거 활용
    has_con_reason = any(word in answer for word in ["과다", "질병", "성인병", "건강에 나빠", "위험"])
    
    score = sum([is_against, has_pro_reason, has_con_reason])
    
    if has_pro_reason: feedback.append("✅ [가] 글 내용 기반 근거 제시")
    else: feedback.append("❌ [가] 글의 필수적 역할을 근거로 활용하지 않았습니다.")
        
    if has_con_reason: feedback.append("✅ [나] 글 내용 기반 반론/주장 제시")
    else: feedback.append("❌ [나] 글의 과다 섭취 문제점을 활용하지 않았습니다.")

    level = "A" if score == 3 else ("C" if score == 2 else "E")
    return level, feedback

def grade_q3(answer):
    feedback = []
    
    # 1. 현재 신체 상태 (가 글 연계)
    if any(word in answer for word in ["땀", "나트륨", "보충", "빠져나간", "소금 먹어"]):
        feedback.append("✅ 땀을 흘린 상황과 나트륨 보충 필요성 연결")
        cond1 = True
    else:
        feedback.append("❌ 땀 흘린 신체 상태와 [가] 글의 내용이 연결되지 않았습니다.")
        cond1 = False

    # 2. 식습관 및 음식 (나 글 연계) - 오개념 방지: 땀 흘렸다고 라면 다 먹으라는 내용 방지
    if any(word in answer for word in ["식습관", "짜게", "컵라면", "과다", "너무 많아", "혈압"]):
        feedback.append("✅ 평소 식습관/라면의 문제점과 [나] 글의 내용 연결")
        cond2 = True
    else:
        feedback.append("❌ 평소 짜게 먹는 식습관 및 컵라면의 위험성이 언급되지 않았습니다.")
        cond2 = False

    # 3. 구체적 대안 및 대화체
    has_alt = any(word in answer for word in ["국물을 버리", "건더기만", "우유", "다른 간식", "대신", "먹지 마"])
    is_conversational = any(word in answer for word in ["어때", "해", "하자", "먹어", "바랄게", "친구야"])
    
    if has_alt and is_conversational:
        feedback.append("✅ 구체적인 대안을 부드러운 대화체로 제시")
        cond3 = True
    elif has_alt:
        feedback.append("⚠️ 구체적 대안은 있으나 대화체 형식이 부족할 수 있습니다.")
        cond3 = True
    else:
        feedback.append("❌ 구체적인 행동 대안(예: 국물 버리기 등)이 없거나 추상적입니다.")
        cond3 = False

    score = sum([cond1, cond2, cond3])
    level = "A" if score == 3 else ("C" if score == 2 else "E")
    return level, feedback

# --- [Streamlit UI 구성] ---
st.set_page_config(page_title="주제 통합적 읽기 자동 채점 시스템", layout="wide")

st.title("📝 서·논술형 평가 자동 채점 (주제 통합적 읽기)")
st.markdown("학생의 답안을 입력하면 성취기준과 채점 기준표에 따라 자동으로 등급(A/C/E)과 피드백을 산출합니다.")

# 문항 1
st.header("📌 [문항 1] 내용 분석 및 종합적 결론 도출")
ans1 = st.text_area("학생 답안 입력 (문항 1):", height=100)
if st.button("문항 1 채점하기"):
    if ans1:
        level, fb = grade_q1(ans1)
        st.subheader(f"🏆 예상 성취수준: {level}")
        for item in fb:
            st.write(item)
        with st.expander("💡 모범 답안 보기"):
            st.info(MODEL_ANSWERS["q1"])
    else:
        st.warning("답안을 입력해주세요.")

st.divider()

# 문항 2
st.header("📌 [문항 2] 실생활 사례 비판 및 관점 수립")
ans2 = st.text_area("학생 답안 입력 (문항 2):", height=100)
if st.button("문항 2 채점하기"):
    if ans2:
        level, fb = grade_q2(ans2)
        st.subheader(f"🏆 예상 성취수준: {level}")
        for item in fb:
            st.write(item)
        with st.expander("💡 모범 답안 보기"):
            st.info(MODEL_ANSWERS["q2"])
    else:
        st.warning("답안을 입력해주세요.")

st.divider()

# 문항 3
st.header("📌 [문항 3] 특정 상황과 독자를 고려한 창의적 재구성")
ans3 = st.text_area("학생 답안 입력 (문항 3):", height=100)
if st.button("문항 3 채점하기"):
    if ans3:
        level, fb = grade_q3(ans3)
        st.subheader(f"🏆 예상 성취수준: {level}")
        for item in fb:
            st.write(item)
        with st.expander("💡 모범 답안 보기"):
            st.info(MODEL_ANSWERS["q3"])
    else:
        st.warning("답안을 입력해주세요.")
