import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import re

# 1. 뉴스 데이터 불러오기
try:
    df = pd.read_csv("naver_baseball_news.csv")
    print("✅ 뉴스 데이터를 성공적으로 불러왔습니다.")
except FileNotFoundError:
    print("❌ 데이터 파일이 없습니다. naver_crawl.py를 먼저 실행해주세요.")
    exit()

# 2. 텍스트 전처리
text = " ".join(df['제목'].tolist())
clean_text = re.sub(r'[^\w\s]', '', text)

# 3. 불용어 처리
stop_words = set(['종합', '영상', '공식발표', 'vs', '왜', '이', '가', '은', '는', '감독', '코치', '경기', '오늘', '내일', '등'])

# 4. 워드 클라우드 생성 설정
font_path = 'C:/Windows/Fonts/malgun.ttf'

# [수정된 부분] colormap을 'prism'에서 'viridis'로 변경했습니다.
wc = WordCloud(
    font_path=font_path,
    background_color='white',
    width=1000,
    height=800,
    stopwords=stop_words,
    colormap='viridis'  # <--- 여기가 에러의 원인이었습니다! 안정적인 색으로 변경 완료.
)

# 5. 이미지 생성
print("🎨 워드 클라우드를 그리는 중입니다...")
wc.generate(clean_text)

# 6. 화면에 보여주기
plt.figure(figsize=(10, 8))
plt.imshow(wc, interpolation="bilinear")
plt.axis('off')
plt.show()

# 파일로 저장
wc.to_file('baseball_wordcloud.png')
print("🎉 완성! 'baseball_wordcloud.png' 파일이 저장되었습니다.")