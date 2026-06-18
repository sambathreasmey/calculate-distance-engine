import oracledb

DB_CONFIG = {
    "user": "SAMBATHREASMEY",
    "password": "qwer",
    "dsn": "localhost/ORCLPDB1"
}

def get_conn():
    return oracledb.connect(**DB_CONFIG)
