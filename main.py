#%% 1
import requests, openpyxl, sys,sqlite3
from bs4 import BeautifulSoup
from pathlib import Path
# المسار لحفظ الملف
the_path = 'my_projects_for_learn/'
# اسم الموقع
the_url = 'https://books.toscrape.com/'

    
resport = requests.get(the_url)
try:
    resport.raise_for_status()
except Exception as exc:
    print ('لم استطع فتح الموقع')
    sys.exit()
    
soup = BeautifulSoup(resport.text,'html.parser')
elemts = soup.select('ul a')
dict_of_divisions_links = {}
list_of_divisions = []

for elemt in elemts:
    key = elemt.text
    value = elemt.get('href')
    clean_key = ' '.join(key.split()).lower()
    list_of_divisions.append(clean_key)
    dict_of_divisions_links.setdefault(clean_key,(the_url+value))

#%% 2
def choice_user(data_divisions:list) -> list:
    print ('اختر قسم من هذه الاقسام علشان اسجعل الكتب الموجودة في داخلة او اختر all')
    data_divisions.sort()
    print(data_divisions)
    name_divistions = []
    while True :
        user_input = input('> ')

        if user_input.lower() in data_divisions:
            name_divistions.append(user_input) # str
            break
        elif user_input.lower() == 'all':
            name_divistions.extend(data_divisions) # list
            break
        elif user_input.lower() == 'exit':
            sys.exit()
        else:
            print ('لم اجدة في القائمة حاول مرة اخري او اخرج عن طريق exit')
    
    return name_divistions

data_of_user = choice_user(list_of_divisions)

#%% 3
# وظيفه علشان احدد اسم المنتج و السعر و متوافر او لا
def get_data(divistions_from_user:list,all_divistions:dict):
    # اخزن قوائم كل قائمة بها اسم و سعر و التوافر لكل منتج
    list_of_tuples = []

    for divistion_from_user in divistions_from_user:
        if divistion_from_user in all_divistions:
            the_url = all_divistions.get(divistion_from_user,'لم يتم الحصول علي عنوان')
            web = requests.get(the_url)
            try:
                web.raise_for_status()
            except Exception as exc:
                print (exc)
                continue
            soup = BeautifulSoup(web.text,'html.parser')
            product_books = soup.select('article.product_pod')
            # اعمل حلقة علشان اخد اسم كل كتاب

            for product_book in product_books:
                # الحصول علي الاسم
                elemt_name = product_book.select_one('h3 a')
                name_book = elemt_name.get('title')
                # الحصول علي السعر
                elemt_price = product_book.select_one('p.price_color')
                price_book = elemt_price.get_text().strip()
                # الحصول علي متاح او لا
                elemt_availability = product_book.select_one('p.instock.availability')
                availability_book = elemt_availability.get_text().strip()

                list_of_tuples.append((name_book , price_book , availability_book))
            
        else:
            print ('الرابط غير موجود')
            
    return list_of_tuples
            
output_data = get_data(data_of_user,dict_of_divisions_links)


#%% 4
Path().mkdir()
# تسجيل البيانات داخل ملف اكسيل
def creat_xlex(data:list) ->list:

    wb = openpyxl.workbook()
    print (wb.sheetnames)
creat_xlex(output_data)
#%% 5
# تسجيل البيانات داخل ملف sqlite3
def creat_db(data:list) ->list:

    with sqlite3.connect('my_projects_for_learn\data_from_script.db', isolation_level=None) as db:
        curseu = db.cursor()
        curseu.execute('CREATE TABLE IF NOT EXISTS data (name TEXT, price REAL, availability TEXT)')
        curseu.executemany('INSERT INTO data VALUES ( ? , ? , ? )',data)
        db.commit()

creat_db(output_data)





if __name__ == "__main__":
    choice_user()
