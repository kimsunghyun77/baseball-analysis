import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import matplotlib.font_manager as fm
import os
import re

# 1. 한글 폰트 설정 (그래프에서 한글 깨짐 방지)
# Windows 사용자인 경우 맑은 고딕으로 설정
plt.rc('font', family='Malgun Gothic') 
plt.rcParams['axes.unicode_minus'] = False

# 2. 아까 수집한 뉴스 데이터 불러오기
try:
    df = pd.read_csv("naver_baseball_news.csv")
    print("✅ 뉴스 데이터를 불러왔습니다.")
except FileNotFoundError:
    print("❌ csv 파일이 없습니다. naver_crawl.py를 먼저 실행해주세요!")
    exit()

# 3. 텍스트 분석 (NLP 맛보기)
# 제목들을 전부 가져와서 단어 단위로 쪼갭니다.
all_titles = df['제목'].tolist()
words = []

for title in all_titles:
    # 특수문자 제거 ([ ] 등)
    clean_title = re.sub(r'[^\w\s]', ' ', title)
    # 공백 기준으로 단어 나누기
    split_words = clean_title.split()
    words.extend(split_words)

# 4. 불용어(쓸모없는 단어) 제거하기 - 여기가 '데이터 정제'의 핵심!
stop_words = ['종합', '영상', '공식발표', 'vs', '왜', '이', '가', '은', '는', '감독', '코치']
filtered_words = [w for w in words if w not in stop_words and len(w) > 1]

# 5. 가장 많이 나온 단어 20개 세기
word_counts = Counter(filtered_words)
top_20 = word_counts.most_common(20)

# 데이터프레임으로 변환 (그래프 그리기 위해)
top_df = pd.DataFrame(top_20, columns=['단어', '빈도수'])

# 6. 시각화
plt.figure(figsize=(12, 6))
sns.barplot(x='빈도수', y='단어', data=top_df, palette='viridis')
plt.title('오늘의 야구 뉴스 키워드 Top 20', fontsize=15)
plt.show()

print("\n📊 분석 결과:")
print(top_df)