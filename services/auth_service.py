from configparser import ConfigParser

import requests

from services import logged_in_user_info
from utils.contants import Constant

def login_service(username, password):
    res = requests.post(Constant.BASE_URL + "/v2/auth/login",
        json={
            "username": username,
            "password": password
        }, headers={"Content-Type": "application/json"})
    return res

def save_login_token(login_token):
    config = ConfigParser()
    config["AUTH_TOKEN"] = {"auth_token": login_token}
    with open(Constant.APP_CONFIG_FILE, "w") as configfile:
        config.write(configfile)

def remove_login_token():
    config = ConfigParser()
    config.read(Constant.APP_CONFIG_FILE)
    if config.has_section("AUTH_TOKEN") and config.has_option("AUTH_TOKEN", "auth_token"):
        config.remove_option("AUTH_TOKEN", "auth_token")
        with open(Constant.APP_CONFIG_FILE, "w") as configfile:
            config.write(configfile)


def is_logged_in():
    try:
        token = get_login_token()
        if not token:
            return False

        res = get_user_info()

        if res.status_code == 200:
            logged_in_user_info.user_info = res.json()["Data"]
            return True
        else:
            # Optional: you could remove the token if it's invalid
            remove_login_token()
            return False

    except Exception as e:
        # Optional: log exception for debugging
        print(f"Login check failed: {e}")
        return False


def get_login_token():
    config = ConfigParser()
    config.read(Constant.APP_CONFIG_FILE)
    return config.get("AUTH_TOKEN", "auth_token")

def get_user_info():
    res = requests.get(Constant.BASE_URL + "/v2/user/info", headers={"Content-Type": "application/json", "Authorization": "Bearer " + get_login_token()})
    return res

