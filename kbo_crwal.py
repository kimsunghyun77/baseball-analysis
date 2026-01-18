import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

# 1. 타겟 URL: 네이버 스포츠 야구 '최신 뉴스'
# (날짜별로 뉴스 리스트가 있는 페이지입니다)
url = "https://sports.news.naver.com/kbaseball/news/index?isphoto=N"

# 2. 헤더 설정 (네이버는 이것만 있어도 잘 열어줍니다)
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/91.0.4472.124 Safari/537.36"
}

print("🌐 네이버 스포츠 뉴스에 접속합니다...")
response = requests.get(url, headers=headers)

# 3. 데이터 파싱
if response.status_code == 200:
    print("✅ 접속 성공! 뉴스 제목을 수집합니다.")
    
    # 네이버 스포츠는 뉴스 리스트를 JSON(데이터 덩어리) 형태로 숨겨두고 있습니다.
    # 그래서 HTML 파싱(BeautifulSoup)보다 더 쉬운 방법으로 가져올 수 있습니다.
    
    # 실제 기사 리스트를 주는 API 주소로 바로 접속해봅시다. (개발자 도구로 찾은 주소)
    api_url = "https://sports.news.naver.com/kbaseball/news/list?isphoto=N&type=latest"
    
    json_response = requests.get(api_url, headers=headers).json()
    
    # JSON 구조 안에 있는 'list' 꺼내기
    news_list = json_response['list']
    
    # 우리가 필요한 정보만 쏙쏙 뽑아서 리스트에 담기
    data = []
    for news in news_list:
        data.append({
            "제목": news['title'],
            "내용요약": news['oid'], # 언론사 ID 등
            "작성시간": news['datetime'],
            "링크": f"https://sports.news.naver.com/kbaseball/news/read?oid={news['oid']}&aid={news['aid']}"
        })
    
    # 4. 데이터프레임 변환
    df = pd.DataFrame(data)
    
    # 5. 결과 출력
    print(f"📊 총 {len(df)}개의 최신 기사를 수집했습니다!")
    print(df[['작성시간', '제목']].head(10))
    
    # 6. 저장
    df.to_csv("naver_baseball_news.csv", index=False, encoding='utf-8-sig')
    print("💾 'naver_baseball_news.csv' 저장 완료!")

else:
    print(f"❌ 접속 실패: {response.status_code}")