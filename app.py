import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pybaseball import batting_stats
from sklearn.linear_model import LinearRegression

# 1. 페이지 설정
st.set_page_config(page_title="MLB 회귀 분석", layout="wide")
st.title("⚾ 타구 속도(Exit Velocity)로 홈런(HR) 예측하기")
st.markdown("**'이미지 조언' 반영:** 실제 데이터 수집 -> 전처리 -> 회귀 분석(Regression)")

# 2. 데이터 수집 (캐싱을 사용해 속도 향상)
@st.cache_data
def load_data():
    # 2024년 MLB 타자 데이터 가져오기 (qual=True: 규정 타석 채운 선수만)
    data = batting_stats(2024, qual=True)
    return data

with st.spinner('데이터를 긁어오는 중입니다... (약 10~20초 소요)'):
    df = load_data()

# 3. 데이터 전처리 (Data Cleaning) - 여기가 '실력'이 느는 구간!
# 필요한 컬럼만 선택: 이름, 팀, 홈런, 평균 타구 속도(EV), 발사각(LA)
# 실제 데이터에는 'EV' 컬럼이 타구 속도입니다.
# [수정 전] 문제가 된 코드
# target_df = df[['Name', 'Team', 'HR', 'EV', 'FlyBall%']].copy()

# [수정 후] FlyBall%를 제거한 안전한 코드
# EV(타구속도)가 없는 경우도 있어서, EV 컬럼이 있는지 확인하는 안전장치를 추가했습니다.

# 1. EV(타구속도) 컬럼 이름 확인 (가끔 'ExitVelocity'로 나올 때도 있음)
# 데이터에 있는 컬럼들 중 EV와 비슷한 게 있는지 찾기 위한 코드입니다.
if 'EV' in df.columns:
    target_col = 'EV'
else:
    # 만약 EV가 없다면, 일단 실행되게 하기 위해 다른 컬럼을 임시로 씁니다 (보통은 EV로 들어옵니다)
    st.error("데이터에 'EV' 컬럼이 없습니다. 컬럼 목록을 확인해주세요.")
    st.write(df.columns) # 컬럼 목록을 화면에 뿌려서 확인
    target_col = 'HR' # 임시 방편

# 2. 필요한 컬럼만 선택 (FlyBall% 제거함)
target_df = df[['Name', 'Team', 'HR', target_col]].copy()

# 3. 결측치 제거
target_df = target_df.dropna()

# 4. 사이드바 옵션
st.sidebar.header("데이터 필터링")
min_hr = st.sidebar.slider("최소 홈런 개수", 0, 60, 10)
filtered_df = target_df[target_df['HR'] >= min_hr]

# 5. 메인 화면 구성
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader(f"📊 분석 대상: {len(filtered_df)}명")
    st.dataframe(filtered_df.sort_values(by='HR', ascending=False), height=400)

with col2:
    st.subheader("📈 단순 선형 회귀 (Linear Regression)")
    
    # 시각화 (Seaborn + Matplotlib)
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # 산점도(Scatter)와 회귀선(Reg plot) 그리기
    # x축: 타구 속도(EV), y축: 홈런(HR)
    sns.regplot(x='EV', y='HR', data=filtered_df, ax=ax, color='red', scatter_kws={'s': 50, 'alpha': 0.6})
    
    # 그래프 꾸미기
    ax.set_title('Exit Velocity vs Home Runs (2024 MLB)', fontsize=15)
    ax.set_xlabel('Average Exit Velocity (mph)', fontsize=12)
    ax.set_ylabel('Home Runs', fontsize=12)
    
    # 주요 선수 이름 표시 (상위 5명만)
    top_players = filtered_df.sort_values(by='HR', ascending=False).head(5)
    for i, row in top_players.iterrows():
        ax.text(row['EV'], row['HR']+1, row['Name'], fontsize=9, fontweight='bold')

    st.pyplot(fig)

# 6. 머신러닝 모델링 (Scikit-learn 맛보기)
X = filtered_df[['EV']] # 입력: 타구 속도
y = filtered_df['HR']   # 정답: 홈런

model = LinearRegression()
model.fit(X, y)

# 회귀 계수 출력
st.info(f"""
💡 **회귀 분석 결과 해석**
* **기울기 (Coefficient):** {model.coef_[0]:.2f} 
* **해석:** 평균 타구 속도가 **1 mph 빨라질 때마다**, 시즌 홈런은 약 **{model.coef_[0]:.2f}개** 늘어날 것으로 예측됩니다.
""")