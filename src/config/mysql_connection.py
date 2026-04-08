import pymysql

def get_mysql_connection():
  return pymysql.connect(
    host="localhost",
    user="root",
    password="12345",
    database="mercancia",
    cursorclass=pymysql.cursors.DictCursor
  )