# -*- coding: utf-8 -*-
"""
TencentBlueKing is pleased to support the open source community by making
蓝鲸智云 - 蓝鲸桌面 (BlueKing - bkconsole) available.
Copyright (C) 2022 THL A29 Limited,
a Tencent company. All rights reserved.
Licensed under the MIT License (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at http://opensource.org/licenses/MIT
Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on
an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
either express or implied. See the License for the
specific language governing permissions and limitations under the License.

We undertake not to change the open source license (MIT license) applicable

to the current version of the project delivered to anyone in the future.

环境配置 - 环境变量读取
"""

import environ

from conf import default
from conf.default import APP_ID, LANGUAGE_COOKIE_NAME
from conf.kms import get_kms_setting

env = environ.Env()

# Generic Django project settings
DEBUG = env.bool("DEBUG", False)

# 存量环境均使用 conf.default 中的默认值，信封未提供时不能变更，否则已签名的会话等数据将失效
SECRET_KEY = get_kms_setting("SECRET_KEY", "django.default.secret_key", default.SECRET_KEY, warn_plaintext=False)

# 数据库配置信息
DATABASES = {
    "default": {
        "ENGINE": env.str("BK_PAAS_DATABASE_ENGINE", "django.db.backends.mysql"),
        "NAME": env.str("BK_PAAS_DATABASE_NAME", "open_paas"),
        "USER": get_kms_setting(
            "BK_PAAS_DATABASE_USER",
            "mysql.open_paas.username",
            env.str("BK_PAAS_DATABASE_USER"),
            warn_plaintext=False,
        ),
        "PASSWORD": get_kms_setting(
            "BK_PAAS_DATABASE_PASSWORD",
            "mysql.open_paas.password",
            env.str("BK_PAAS_DATABASE_PASSWORD"),
            required=True,
        ),
        "HOST": env.str("BK_PAAS_DATABASE_HOST", ""),
        "PORT": env.int("BK_PAAS_DATABASE_PORT"),
    }
}

# 数据库 ssl 配置
BK_PAAS_DATABASE_TLS_ENABLED = env.bool("BK_PAAS_DATABASE_TLS_ENABLED", False)
if BK_PAAS_DATABASE_TLS_ENABLED:
    default_ssl_options = {
        "ca": env.str("BK_PAAS_DATABASE_TLS_CERT_CA_FILE", ""),
    }
    # mTLS
    default_cert_file = env.str("BK_PAAS_DATABASE_TLS_CERT_FILE", "")
    default_key_file = env.str("BK_PAAS_DATABASE_TLS_CERT_KEY_FILE", "")
    if default_cert_file and default_key_file:
        default_ssl_options["cert"] = default_cert_file
        default_ssl_options["key"] = default_key_file
    # 跳过主机名/IP 验证，会降低安全性，正式环境不能开启
    check_hostname = env.bool("BK_PAAS_DATABASE_TLS_CHECK_HOSTNAME", True)
    default_ssl_options["check_hostname"] = check_hostname

    if "OPTIONS" not in DATABASES["default"]:
        DATABASES["default"]["OPTIONS"] = {}
    DATABASES["default"]["OPTIONS"]["ssl"] = default_ssl_options

# 是否展示蓝鲸产品版本信息
IS_BK_SUITE_ENABLED = env.bool("IS_BK_SUITE_ENABLED", False)
if IS_BK_SUITE_ENABLED:
    DATABASES['bksuite'] = {
        "ENGINE": env.str("BK_PAAS_DATABASE_ENGINE", "django.db.backends.mysql"),
        "NAME": env.str("BK_SUITE_DATABASE_NAME", "bksuite_common"),
        "USER": get_kms_setting(
            "BK_SUITE_DATABASE_USER",
            "mysql.bk_suite.username",
            env.str("BK_SUITE_DATABASE_USER", ""),
            warn_plaintext=False,
        ),
        "PASSWORD": get_kms_setting(
            "BK_SUITE_DATABASE_PASSWORD",
            "mysql.bk_suite.password",
            env.str("BK_SUITE_DATABASE_PASSWORD", ""),
            required=True,
        ),
        "HOST": env.str("BK_SUITE_DATABASE_HOST", ""),
        "PORT": env.int("BK_SUITE_DATABASE_PORT", ""),
    }

# 与 ESB 通信的密钥
BK_APP_SECRET = get_kms_setting(
    "BK_PAAS_SECRET_KEY",
    "bkapp_id_secret.default.app_secret",
    env.str("BK_PAAS_SECRET_KEY"),
    required=True,
)
ESB_TOKEN = BK_APP_SECRET

# website
# domain
PAAS_DOMAIN = env.str("BK_PAAS_PUBLIC_ADDR")
# schema = http/https, default http,
HTTP_SCHEMA = env.str("BK_PAAS_HTTP_SCHEMA", "http")

# cookie访问域
BK_COOKIE_DOMAIN = "." + env.str("BK_DOMAIN")
# Django 4.0 会参考 Origin Header，如果使用了 CSRF_COOKIE_NAME，就需要在 settings 中额外配置 CSRF_TRUSTED_ORIGINS
# 且必须配置协议和域名
# https://docs.djangoproject.com/en/dev/releases/4.0/#format-change
CSRF_TRUSTED_ORIGINS = [f"http://*{BK_COOKIE_DOMAIN}", f"https://*{BK_COOKIE_DOMAIN}"]

# 内部访问地址，在配置的时候就添加上协议，防止与上面的 HTTP_SCHEMA 概念冲突
# 统一登录服务API访问地址
LOGIN_HOST = env.str("BK_LOGIN_API_URL", "http://bk-login-web")
BK_COMPONENT_API_URL = env.str("BK_COMPONENT_API_URL", "http://bkapi.example.com")
BK_IAM_API_URL = env.str("BK_IAM_API_URL", "http://bkiam-web")
BK_API_URL_TMPL = env.str("BK_API_URL_TMPL", "http://bkapi.example.com/api/{api_name}")

# 登录访问的域名，代码中会自动拼接 /login/ 地址
LOGIN_DOMAIN = env.str("BK_LOGIN_DOMAIN", "")
# PaaS3.0 开发者中心的访问地址，不填则展示 PaaS2.0 开发者中心访问地址
BK_PAAS3_URL = env.str("BK_PAAS3_URL", "")

# 兼容二进制版本的变量
BK_USER_APP_CODE = env.str("BK_USER_APP_CODE", "bk_usermgr")
# 用户管理访问地址
BK_USER_URL = env.str("BK_USER_URL", "")
# 权限中心使用的 bk_app_code
BK_IAM_APP_CODE = env.str("BK_IAM_APP_CODE", "bk_iam")
# 权限中心展示名称。未配置时中文默认“权限中心”、英文默认“IAM”
# 自定义文案不在翻译目录中，英文环境需单独配置 BK_IAM_APP_NAME_EN，否则仍展示中文名称
BK_IAM_APP_NAME = env.str("BK_IAM_APP_NAME", "")
BK_IAM_APP_NAME_EN = env.str("BK_IAM_APP_NAME_EN", "")

# 证书服务
IS_CERTIFICATE_SVC_ENABLED = env.bool("BK_PAAS_CONSOLE_IS_CERTIFICATE_SVC_ENABLED", False)
CERTIFICATE_DIR = env.str("BK_PAAS_CONSOLE_CERT_PATH", "")
CERTIFICATE_SERVER_DOMAIN = env.str("BK_PAAS_CONSOLE_CERT_SERVER_LOCAL_ADDR", "")

# 是否接入权限中心
IS_IAM_ENABLED = env.bool("IS_IAM_ENABLED", False)

# host for cc
HOST_CC = env.str("BK_CMDB_ADDR", "")
# host for job
HOST_JOB = env.str("BK_JOB_ADDR", "")


# 蓝鲸版本号
BK_VERSION = env.str("BK_VERSION", "7.0")
# 是否开启评分功能
IS_APP_STAR_ENABLED = env.bool("IS_APP_STAR_ENABLED", False)
# 蓝鲸文档中心地址，默认为官网地址
BK_DOCS_URL_PREFIX = env.str("BK_DOCS_URL_PREFIX", "https://bk.tencent.com/docs")


# 通知中心的功能可通过配置开启
IS_BK_NOTICE_ENABLED = env.bool("IS_BK_NOTICE_ENABLED", False)
BK_NOTICE_ENV = env.str("BK_NOTICE_ENV", "prod")
BK_NOTICE = {
    "STAGE": BK_NOTICE_ENV,
    "LANGUAGE_COOKIE_NAME": LANGUAGE_COOKIE_NAME,
    "DEFAULT_LANGUAGE": "en",
    "PLATFORM": APP_ID,  # 平台注册的 code，用于获取系统通知消息时进行过滤
    "BK_API_APP_CODE": APP_ID,  # 用于调用 apigw 认证
    "BK_API_SECRET_KEY": ESB_TOKEN,
    "BK_API_URL_TMPL": BK_API_URL_TMPL,
}

# 产品 title/footer/name/logo 等资源自定义配置的路径
BK_SHARED_RES_URL = env.str("BK_SHARED_RES_URL", "")

# 是否开启多租户
ENABLE_MULTI_TENANT_MODE = env.str("ENABLE_MULTI_TENANT_MODE", False)

# 全租户应用的开发者负责人展示信息，未设置则展示租户 ID
GLOBAL_TENANT_APP_DEVELOPER = env.str("MULTI_TENANT_APP_DEVELOPER", "")

try:
    from conf.local_settings import *  # noqa
except ImportError:
    pass
