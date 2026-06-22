import requests
from bs4 import BeautifulSoup
from googletrans import Translator
import tkinter as tk
from tkinter import messagebox, font, Scrollbar, END


def fetch_page_content(url):
    global headers
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT   10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
    }
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    return soup

def translate_text(text):
    translator = Translator()
    translated = translator.translate(text, dest='ko')
    return translated.text

def start_translation():
    global url
    url= url_entry.get()
    if not url:
        messagebox.showerror("오류", "URL을 입력해주세요.")
        return
    soup = fetch_page_content(url)

    body_frame.pack(fill=tk.BOTH, expand=True)

    #   제목 추출
    title_div = soup.find('div', class_='contents1')
    title = title_div.find('a').text if title_div else "제목을 찾을   수 없습니다."
    title_label = tk.Label(top_frame, text="제목: " +translate_text(title), font=("Arial",   14), wraplength=250)
    title_label.pack(fill=tk.BOTH, expand=True)


    #   소제목 추출
    sub_title_elements = soup.find_all(class_='novel_subtitle')
    sub_title = [translate_text(element.text) for element in sub_title_elements]
    sub_title = ' '.join(sub_title) if sub_title else "소제목을 찾을   수 없습니다."
    sub_title_label = tk.Label(top_frame, text="소제목: "+sub_title, font=("Arial",   12), wraplength=250)
    sub_title_label.pack(fill=tk.BOTH, expand=True)

    # 본문 추출 및 번역
    body_div = soup.find('div', id='novel_honbun')
    body_text = []
    if body_div:
        for p in body_div.find_all('p', id=lambda value: value and value.startswith('L')):
            text = p.get_text(strip=True)  # 태그  내의 텍스트를  가져오고  공백  제거
            if len(text) >  0:  # 텍스트 길이가  0이  아닌  경우에만 번역 작업  수행
                translated_text = translate_text(text)
                if translated_text:
                    body_text.append(translated_text+'\n\n')
    else:
        body_text.append("본문을 찾을   수 없습니다.")

    # 본문 Text  위젯 생성 및 설정
    body_text_widget = tk.Text(body_frame, wrap=tk.WORD, font=("Arial",   10))
    body_text_widget.insert(tk.END, ''.join(body_text))
    body_text_widget.pack(fill=tk.BOTH, expand=True)
    

    #  이전   화,   다음   화 버튼 표시
    url_label.forget()
    url_entry.forget()
    translate_button.forget()
    prev_button.pack(side=tk.BOTTOM)
    next_button.pack(side=tk.BOTTOM)

def next_page():
    global url
    last_number = url.split('/')[-2]
    new_number = str(int(last_number) +  1)
    new_url = url.replace(last_number, new_number)
        
    # 새로운 URL에  대한  요청을  보내 페이지의  가용성을 확인
    response = requests.get(new_url, headers=headers)
    if response.status_code !=  200:
        # 응답 코드가  200이  아니면  마지막 페이지임을 알리는 메시지  박스를 표시
        messagebox.showerror("알림", "마지막 페이지입니다.")
    else:
        # 응답 코드가  200이면  다음 페이지로  이동
        url = new_url
        fetch_page_content(url)
        start_translation()

def prev_page():
    global url
    if '/1/' in url:
        messagebox.showerror("알림", "첫 페이지입니다.")
    else:
        last_number = url.split('/')[-2]
        new_number = str(int(last_number) -   1)
        url = url.replace(last_number, new_number)
        fetch_page_content(url)
        start_translation()




root = tk.Tk()
root.title("웹 페이지 번역기")
root.geometry("720x1280")
root.minsize(250,500)
#  상단 프레임 생성
top_frame = tk.Frame(root)
top_frame.pack(pady=10)  #  상단에  여백 추가

# URL 레이블과 입력 필드
url_label = tk.Label(top_frame, text="URL:")
url_label.pack(side=tk.LEFT)

url_entry = tk.Entry(top_frame)
url_entry.pack(side=tk.LEFT)

# 번역 버튼
translate_button = tk.Button(top_frame, text="번역하기", command=start_translation)
translate_button.pack(side=tk.LEFT)

# 본문을 담을 Frame 생성
body_frame = tk.Frame(root)

#  스크롤바 생성 및 설정
scrollbar = Scrollbar(body_frame, orient=tk.VERTICAL)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

#   이전   화,   다음   화 버튼
prev_button = tk.Button(top_frame, text="이전   화", command=prev_page)
next_button = tk.Button(top_frame, text="다음   화", command=next_page)

root.mainloop()
