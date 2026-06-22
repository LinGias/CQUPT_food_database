import base64
import html
import os
import uuid
from pathlib import Path

import pandas as pd
import streamlit as st

from database import get_connection


# ======================
# Basic config
# ======================

st.set_page_config(
    page_title="重邮校园美食推荐与评价系统",
    page_icon="🍓",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_SHOP = BASE_DIR / "uploads" / "shop"
UPLOAD_DISH = BASE_DIR / "uploads" / "dish"
UPLOAD_AVATAR = BASE_DIR / "uploads" / "avatar"

for folder in (UPLOAD_SHOP, UPLOAD_DISH, UPLOAD_AVATAR):
    folder.mkdir(parents=True, exist_ok=True)


# ======================
# Style
# ======================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@500;700;800;900&display=swap');

    :root {
        --pink: #FF8FB3;
        --pink-2: #FFB7D1;
        --blue: #7DB7FF;
        --blue-2: #BFE1FF;
        --yellow: #FFB84D;
        --bg: #FFF7FB;
        --ink: #26324F;
        --muted: #6E7891;
        --card: rgba(255, 255, 255, 0.86);
        --shadow: 0 8px 24px rgba(120, 120, 160, 0.12);
        --radius: 20px;
    }

    .stApp {
        background:
            radial-gradient(circle at 8% 8%, rgba(255, 183, 209, .35), transparent 28%),
            radial-gradient(circle at 92% 5%, rgba(125, 183, 255, .30), transparent 28%),
            linear-gradient(135deg, #FFF7FB 0%, #F8FBFF 52%, #FFFDF7 100%);
        color: var(--ink);
        font-family: "Nunito", "Microsoft YaHei", sans-serif;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(255, 247, 251, .98), rgba(248, 251, 255, .98));
        border-right: 1px solid rgba(255, 143, 179, .22);
        box-shadow: 10px 0 30px rgba(255, 143, 179, .08);
    }

    section[data-testid="stSidebar"] * {
        font-family: "Nunito", "Microsoft YaHei", sans-serif;
    }

    div[data-testid="stSidebarUserContent"] {
        padding-top: 1rem;
    }

    .block-container {
        padding-top: 1.6rem;
        padding-bottom: 3rem;
        max-width: 1380px;
    }

    h1, h2, h3 {
        color: var(--ink);
        letter-spacing: 0;
    }

    div.stButton > button,
    div[data-testid="stFormSubmitButton"] > button {
        border: 0;
        border-radius: 999px;
        padding: .55rem 1.1rem;
        background: linear-gradient(135deg, #FF8FB3, #FF72A8);
        color: white;
        font-weight: 800;
        box-shadow: 0 8px 18px rgba(255, 143, 179, .30);
        transition: transform .18s ease, box-shadow .18s ease;
    }

    div.stButton > button:hover,
    div[data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 12px 24px rgba(255, 143, 179, .38);
        color: white;
    }

    section[data-testid="stSidebar"] div[data-testid="stRadio"] {
        margin-top: .85rem;
    }

    section[data-testid="stSidebar"] div[data-testid="stRadio"] > label {
        display: none;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] {
        gap: .48rem;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        min-height: 44px;
        width: 100%;
        padding: .58rem .78rem !important;
        border-radius: 16px;
        background: rgba(255, 255, 255, .82);
        border: 1px solid rgba(255, 143, 179, .22);
        box-shadow: 0 6px 16px rgba(120, 120, 160, .07);
        color: #26324F !important;
        font-weight: 900;
        transition: transform .16s ease, background .16s ease, box-shadow .16s ease;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        transform: translateX(2px);
        background: #FFF1F7;
        box-shadow: 0 10px 20px rgba(255, 143, 179, .14);
        color: #B83269 !important;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
        background: linear-gradient(135deg, #FFE1EC, #DCEEFF);
        border: 1px solid rgba(255, 143, 179, .50);
        box-shadow: 0 10px 22px rgba(255, 143, 179, .20);
        color: #9B2F5E !important;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label p,
    section[data-testid="stSidebar"] div[role="radiogroup"] label span,
    section[data-testid="stSidebar"] div[role="radiogroup"] label div[data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] p {
        color: inherit !important;
        font-size: .98rem;
        font-weight: 900;
        opacity: 1 !important;
        visibility: visible !important;
        -webkit-text-fill-color: currentColor !important;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label input {
        display: none;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
        display: none;
    }

    .sidebar-nav-title {
        margin: 1rem 0 .45rem;
        color: #9B2F5E;
        font-size: .86rem;
        font-weight: 900;
        letter-spacing: .04em;
    }

    section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] div.stButton > button {
        width: 100%;
        min-height: 44px;
        justify-content: flex-start;
        border-radius: 16px;
        padding: .62rem .9rem;
        background: rgba(255, 255, 255, .88);
        border: 1px solid rgba(255, 143, 179, .22);
        color: #26324F !important;
        -webkit-text-fill-color: #26324F !important;
        font-weight: 900;
        box-shadow: 0 6px 16px rgba(120, 120, 160, .07);
    }

    section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] div.stButton > button:hover {
        background: #FFF1F7;
        border-color: rgba(255, 143, 179, .42);
        color: #B83269 !important;
        -webkit-text-fill-color: #B83269 !important;
        transform: translateX(2px);
        box-shadow: 0 10px 20px rgba(255, 143, 179, .14);
    }

    section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] div.stButton > button p,
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] div.stButton > button span {
        color: inherit !important;
        -webkit-text-fill-color: currentColor !important;
        font-weight: 900;
        opacity: 1 !important;
    }

    .nav-active {
        width: 100%;
        min-height: 44px;
        display: flex;
        align-items: center;
        gap: .35rem;
        border-radius: 16px;
        padding: .62rem .9rem;
        margin: .15rem 0 .35rem;
        background: linear-gradient(135deg, #FF5F9E, #E94D8F);
        border: 1px solid rgba(255, 95, 158, .75);
        color: #FFFFFF;
        font-weight: 900;
        box-shadow: 0 12px 26px rgba(233, 77, 143, .32);
    }

    .nav-active .nav-dot {
        width: 8px;
        height: 8px;
        border-radius: 99px;
        background: #FFFFFF;
        box-shadow: 0 0 0 4px rgba(255, 255, 255, .20);
    }

    .sidebar-brand {
        padding: 1rem;
        border-radius: 24px;
        background:
            radial-gradient(circle at 90% 10%, rgba(255, 184, 77, .34), transparent 28%),
            linear-gradient(135deg, #FFFFFF, #FFF1F7);
        box-shadow: var(--shadow);
        border: 1px solid rgba(255, 143, 179, .22);
        margin-bottom: 1rem;
    }

    .brand-logo {
        display: flex;
        align-items: center;
        gap: .65rem;
        font-size: 1.2rem;
        font-weight: 900;
        color: #FF6FA4;
    }

    .brand-logo span:first-child {
        width: 42px;
        height: 42px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border-radius: 15px;
        background: linear-gradient(135deg, #FF8FB3, #7DB7FF);
        color: white;
        box-shadow: 0 10px 18px rgba(125, 183, 255, .24);
    }

    .brand-subtitle {
        margin-top: .4rem;
        color: #7E6C7B;
        font-size: .88rem;
        line-height: 1.45;
    }

    .login-card, .soft-panel {
        background: var(--card);
        border: 1px solid rgba(255, 255, 255, .78);
        border-radius: var(--radius);
        box-shadow: var(--shadow);
        padding: 1rem;
        backdrop-filter: blur(10px);
    }

    .login-card {
        background: rgba(255, 246, 250, .92);
        color: #D95F91 !important;
        -webkit-text-fill-color: #D95F91 !important;
        font-weight: 800;
        line-height: 1.65;
    }

    .login-card * {
        color: #D95F91 !important;
        -webkit-text-fill-color: #D95F91 !important;
        opacity: 1 !important;
    }

    .hero {
        position: relative;
        overflow: hidden;
        min-height: 245px;
        border-radius: 30px;
        padding: 2.1rem 2.2rem;
        margin-bottom: 1.4rem;
        background:
            radial-gradient(circle at 82% 18%, rgba(255, 255, 255, .75) 0 8%, transparent 9%),
            radial-gradient(circle at 72% 70%, rgba(255, 184, 77, .28), transparent 24%),
            linear-gradient(135deg, #FFE5F0 0%, #DDEEFF 52%, #FFF7DA 100%);
        box-shadow: 0 14px 38px rgba(125, 183, 255, .20);
        border: 1px solid rgba(255, 255, 255, .75);
    }

    .hero > :not(.campus-silhouette) {
        position: relative;
        z-index: 30;
    }

    .hero-content {
        position: relative;
        z-index: 40;
        max-width: calc(100% - 150px);
        display: block;
        color: #253052;
        pointer-events: auto;
    }

    .hero-content,
    .hero-content * {
        opacity: 1 !important;
        visibility: visible !important;
    }

    .hero::before {
        content: "☁︎  ♡  ✦  🌸";
        position: absolute;
        right: 2rem;
        top: 1rem;
        font-size: 2.2rem;
        opacity: .86;
        z-index: 3;
    }

    .hero::after {
        content: "🍱";
        position: absolute;
        right: 5.4rem;
        bottom: 1.2rem;
        width: 92px;
        height: 92px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 30px;
        background:
            radial-gradient(circle at 24% 18%, rgba(255, 184, 77, .28), transparent 28%),
            linear-gradient(135deg, rgba(255, 241, 247, .86), rgba(255, 255, 255, .70));
        border: 1px solid rgba(255, 255, 255, .74);
        box-shadow: 0 14px 28px rgba(255, 143, 179, .18);
        font-size: 3.1rem;
        transform: rotate(-8deg);
        z-index: 3;
    }

    .campus-silhouette {
        position: absolute;
        left: 2.2rem;
        right: 9rem;
        bottom: -8px;
        height: 118px;
        opacity: .13;
        z-index: 1;
        pointer-events: none;
        color: #253052;
    }

    .campus-silhouette svg {
        width: 100%;
        height: 100%;
        display: block;
    }

    .hero-kicker {
        width: fit-content;
        padding: .38rem .8rem;
        border-radius: 999px;
        background: rgba(255, 255, 255, .66);
        color: #FF6FA4;
        font-weight: 900;
        border: 1px solid rgba(255, 143, 179, .20);
    }

    .hero-title {
        margin: .75rem 0 .2rem;
        font-size: clamp(2rem, 4vw, 3.4rem);
        line-height: 1.05;
        font-weight: 900;
        color: #253052 !important;
        -webkit-text-fill-color: #253052 !important;
        text-shadow: 0 2px 0 rgba(255, 255, 255, .45);
    }

    .hero-en {
        color: #568DDC !important;
        -webkit-text-fill-color: #568DDC !important;
        font-size: 1.05rem;
        font-weight: 800;
        margin-bottom: .75rem;
    }

    .hero-slogan {
        color: #68566A !important;
        -webkit-text-fill-color: #68566A !important;
        font-size: 1.1rem;
        font-weight: 700;
    }

    .hero-badges {
        display: flex;
        flex-wrap: wrap;
        gap: .55rem;
        margin-top: 1.1rem;
    }

    .badge {
        border-radius: 999px;
        padding: .44rem .8rem;
        background: rgba(255,255,255,.62);
        color: #4F5B78;
        font-weight: 800;
        border: 1px solid rgba(255,255,255,.7);
    }

    .section-title {
        display: flex;
        align-items: center;
        gap: .55rem;
        margin: 1.2rem 0 .75rem;
        font-size: 1.35rem;
        font-weight: 900;
        color: #26324F;
    }

    .section-title .dot {
        width: 13px;
        height: 13px;
        border-radius: 99px;
        background: linear-gradient(135deg, #FF8FB3, #FFB84D);
        box-shadow: 0 0 0 7px rgba(255, 143, 179, .15);
    }

    .food-card, .comment-card, .stat-card, .profile-card {
        background: var(--card);
        border-radius: var(--radius);
        box-shadow: var(--shadow);
        border: 1px solid rgba(255, 255, 255, .74);
        overflow: hidden;
        backdrop-filter: blur(8px);
    }

    .food-card {
        margin-bottom: 1rem;
    }

    .card-img {
        width: 100%;
        aspect-ratio: 1.42 / 1;
        object-fit: cover;
        display: block;
        background: linear-gradient(135deg, #FFE4EF, #DCEEFF);
    }

    .card-body {
        padding: .95rem 1rem 1.05rem;
    }

    .card-title {
        margin: 0 0 .35rem;
        color: #26324F;
        font-size: 1.05rem;
        font-weight: 900;
        line-height: 1.25;
    }

    .meta {
        color: var(--muted);
        font-size: .9rem;
        line-height: 1.7;
    }

    .stars {
        color: #FFB84D;
        font-weight: 900;
    }

    .pill {
        display: inline-block;
        margin-top: .45rem;
        padding: .26rem .58rem;
        border-radius: 999px;
        background: #FFF1F7;
        color: #FF6FA4;
        font-size: .8rem;
        font-weight: 900;
    }

    .comment-card {
        padding: 1rem;
        margin-bottom: .85rem;
    }

    .comment-head {
        display: flex;
        align-items: center;
        gap: .7rem;
        margin-bottom: .55rem;
    }

    .avatar {
        width: 46px;
        height: 46px;
        border-radius: 16px;
        object-fit: cover;
        background: linear-gradient(135deg, #FFB7D1, #BFE1FF);
        flex: 0 0 auto;
    }

    .avatar-fallback {
        width: 46px;
        height: 46px;
        border-radius: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(135deg, #FFB7D1, #BFE1FF);
        color: white;
        font-weight: 900;
        flex: 0 0 auto;
    }

    .comment-user {
        font-weight: 900;
        color: #26324F;
    }

    .comment-time {
        font-size: .78rem;
        color: #8790A5;
    }

    .comment-text {
        color: #596174;
        line-height: 1.68;
        margin: .45rem 0 0;
    }

    .stat-card {
        padding: 1.05rem 1.15rem;
        min-height: 116px;
        position: relative;
        min-width: 0;
    }

    .stat-card::after {
        content: "✦";
        position: absolute;
        right: 1rem;
        top: .7rem;
        color: rgba(255,255,255,.85);
        font-size: 1.6rem;
    }

    .stat-label {
        color: rgba(38, 50, 79, .72);
        font-weight: 900;
        font-size: .95rem;
        line-height: 1.35;
        white-space: nowrap;
        word-break: keep-all;
        overflow-wrap: normal;
    }

    .stat-value {
        margin-top: .55rem;
        font-size: 2rem;
        font-weight: 900;
        color: #26324F;
    }

    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(132px, 1fr));
        gap: 1rem;
        width: 100%;
    }

    .stat-pink { background: linear-gradient(135deg, #FFE2EE, #FFFFFF); }
    .stat-blue { background: linear-gradient(135deg, #DCEEFF, #FFFFFF); }
    .stat-yellow { background: linear-gradient(135deg, #FFF0CA, #FFFFFF); }
    .stat-mint { background: linear-gradient(135deg, #DDF7EE, #FFFFFF); }

    .rank-panel {
        margin-top: 1rem;
        padding: 1.05rem;
        border-radius: 22px;
        background: rgba(255, 255, 255, .84);
        border: 1px solid rgba(255, 143, 179, .18);
        box-shadow: var(--shadow);
    }

    .rank-item {
        padding: .78rem 0;
        border-bottom: 1px dashed rgba(255, 143, 179, .24);
    }

    .rank-item:last-child {
        border-bottom: 0;
        padding-bottom: .1rem;
    }

    .rank-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: .8rem;
        margin-bottom: .48rem;
    }

    .rank-name {
        color: #26324F;
        font-weight: 900;
        overflow-wrap: anywhere;
    }

    .rank-meta {
        margin-top: .12rem;
        color: #7E6C7B;
        font-size: .84rem;
        font-weight: 800;
    }

    .rank-value {
        flex: 0 0 auto;
        padding: .22rem .62rem;
        border-radius: 999px;
        color: #B83269;
        background: linear-gradient(135deg, #FFF1F7, #EAF4FF);
        border: 1px solid rgba(255, 143, 179, .22);
        font-weight: 900;
        white-space: nowrap;
    }

    .rank-track {
        width: 100%;
        height: 12px;
        border-radius: 999px;
        background: rgba(125, 183, 255, .18);
        overflow: hidden;
    }

    .rank-fill {
        height: 100%;
        border-radius: inherit;
        background: linear-gradient(90deg, #FF8FB3, #7DB7FF);
        box-shadow: 0 6px 14px rgba(255, 143, 179, .24);
    }

    .dish-rank-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 1rem;
        margin-top: 1rem;
    }

    .dish-rank-card {
        padding: 1rem;
        border-radius: 22px;
        background: linear-gradient(135deg, rgba(255, 241, 247, .92), rgba(234, 244, 255, .88));
        border: 1px solid rgba(255, 143, 179, .18);
        box-shadow: var(--shadow);
    }

    .dish-rank-card .dish-title {
        color: #26324F;
        font-size: 1.02rem;
        font-weight: 900;
        margin-bottom: .32rem;
    }

    .dish-rank-card .dish-info {
        color: #7E6C7B;
        font-weight: 800;
        font-size: .88rem;
        line-height: 1.75;
    }

    .empty-box {
        padding: 1.2rem;
        border-radius: var(--radius);
        border: 1px dashed rgba(255, 143, 179, .42);
        background: rgba(255,255,255,.65);
        color: #7A6F82;
        text-align: center;
        font-weight: 800;
    }

    .small-note {
        color: #7A6F82;
        font-size: .88rem;
        line-height: 1.55;
    }

    div[data-testid="stDataFrame"] {
        border-radius: 18px;
        overflow: hidden;
        box-shadow: var(--shadow);
    }

    div[data-testid="stTabs"] div[role="tablist"] {
        gap: .6rem;
        background: rgba(255, 255, 255, .58);
        border: 1px solid rgba(255, 143, 179, .16);
        border-radius: 20px;
        padding: .45rem;
        box-shadow: var(--shadow);
    }

    div[data-testid="stTabs"] button[role="tab"] {
        min-height: 42px;
        border-radius: 999px;
        padding: .45rem 1rem;
        background: rgba(255, 255, 255, .72);
        color: #4F5B78 !important;
        font-weight: 900;
        border: 1px solid rgba(255, 143, 179, .14);
    }

    div[data-testid="stTabs"] button[role="tab"] p {
        color: inherit !important;
        font-weight: 900;
        opacity: 1 !important;
        visibility: visible !important;
    }

    div[data-testid="stTabs"] button[role="tab"]:hover {
        background: #FFF1F7;
        color: #FF6FA4 !important;
    }

    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #FF8FB3, #FF72A8);
        color: #FFFFFF !important;
        box-shadow: 0 8px 18px rgba(255, 143, 179, .28);
    }

    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] p {
        color: #FFFFFF !important;
    }

    div[data-testid="stTextInput"] label,
    div[data-testid="stNumberInput"] label,
    div[data-testid="stTextArea"] label,
    div[data-testid="stSelectbox"] label,
    div[data-testid="stFileUploader"] label {
        color: #33405F !important;
        font-weight: 900 !important;
    }

    div[data-testid="stTextInput"] input,
    div[data-testid="stNumberInput"] input,
    div[data-testid="stTextArea"] textarea {
        background:
            linear-gradient(#FFFFFF, #FFFFFF) padding-box,
            linear-gradient(135deg, #FFB7D1, #BFE1FF) border-box !important;
        border: 2px solid transparent !important;
        border-radius: 16px !important;
        color: #26324F !important;
        -webkit-text-fill-color: #26324F !important;
        caret-color: #FF5F9E !important;
        box-shadow: 0 8px 18px rgba(120, 120, 160, .08) !important;
        font-weight: 800 !important;
    }

    div[data-testid="stTextInput"] input::placeholder,
    div[data-testid="stNumberInput"] input::placeholder,
    div[data-testid="stTextArea"] textarea::placeholder {
        color: #D95F91 !important;
        -webkit-text-fill-color: #D95F91 !important;
        opacity: .82 !important;
    }

    div[data-testid="stTextInput"] input:focus,
    div[data-testid="stNumberInput"] input:focus,
    div[data-testid="stTextArea"] textarea:focus {
        border-color: transparent !important;
        box-shadow: 0 0 0 4px rgba(255, 143, 179, .18), 0 10px 22px rgba(125, 183, 255, .12) !important;
    }

    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        background:
            linear-gradient(#FFFFFF, #FFFFFF) padding-box,
            linear-gradient(135deg, #FFB7D1, #BFE1FF) border-box !important;
        border: 2px solid transparent !important;
        border-radius: 16px !important;
        color: #26324F !important;
        box-shadow: 0 8px 18px rgba(120, 120, 160, .08) !important;
    }

    div[data-testid="stSelectbox"] div[data-baseweb="select"] span,
    div[data-testid="stSelectbox"] div[data-baseweb="select"] div {
        color: #26324F !important;
        -webkit-text-fill-color: #26324F !important;
        font-weight: 800 !important;
    }

    div[data-testid="stFileUploader"] section {
        background: linear-gradient(135deg, rgba(255, 241, 247, .90), rgba(248, 251, 255, .95)) !important;
        border: 2px dashed rgba(255, 143, 179, .46) !important;
        border-radius: 18px !important;
        color: #9B2F5E !important;
    }

    div[data-testid="stFileUploader"] section * {
        color: #9B2F5E !important;
        -webkit-text-fill-color: #9B2F5E !important;
        opacity: 1 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ======================
# Helpers
# ======================

def safe_text(value, default=""):
    if value is None:
        return default
    if pd.isna(value):
        return default
    return str(value)


def money(value):
    if value is None or pd.isna(value):
        return "暂无"
    try:
        return f"{float(value):.1f} 元"
    except (TypeError, ValueError):
        return f"{value} 元"


def stars(score):
    try:
        score_int = max(0, min(5, int(round(float(score)))))
    except (TypeError, ValueError):
        score_int = 0
    return "★" * score_int + "☆" * (5 - score_int)


def normalize_path(path):
    if not path:
        return None
    path = str(path).strip()
    if not path:
        return None
    path = path.replace("\\", "/")
    return path


def existing_path(path):
    path = normalize_path(path)
    if not path:
        return None

    candidates = [Path(path)]
    if not Path(path).is_absolute():
        candidates.append(BASE_DIR / path)

    for candidate in candidates:
        try:
            if os.path.exists(candidate):
                return str(candidate)
        except OSError:
            continue
    return None


def file_to_data_uri(path):
    path = existing_path(path)
    if not path:
        return None
    ext = Path(path).suffix.lower().lstrip(".") or "png"
    mime = "jpeg" if ext in {"jpg", "jpeg"} else ext
    try:
        with open(path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
        return f"data:image/{mime};base64,{encoded}"
    except OSError:
        return None


def placeholder_data_uri(kind="shop"):
    label = {"shop": "🏫", "dish": "🍱", "avatar": "🎀"}.get(kind, "🍓")
    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg" width="720" height="500" viewBox="0 0 720 500">
      <defs>
        <linearGradient id="g" x1="0" x2="1" y1="0" y2="1">
          <stop offset="0" stop-color="#FFE2EE"/>
          <stop offset="0.52" stop-color="#DCEEFF"/>
          <stop offset="1" stop-color="#FFF0CA"/>
        </linearGradient>
      </defs>
      <rect width="720" height="500" rx="42" fill="url(#g)"/>
      <circle cx="112" cy="96" r="54" fill="#ffffff" opacity=".55"/>
      <circle cx="606" cy="116" r="72" fill="#ffffff" opacity=".45"/>
      <circle cx="560" cy="390" r="88" fill="#ffffff" opacity=".35"/>
      <text x="50%" y="46%" dominant-baseline="middle" text-anchor="middle" font-size="112">{label}</text>
      <text x="50%" y="64%" dominant-baseline="middle" text-anchor="middle"
            font-family="Arial, sans-serif" font-size="34" font-weight="700" fill="#6E7891">
        CQUPT Food Guide
      </text>
    </svg>
    """
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("utf-8")


def img_src(path, kind="shop"):
    return file_to_data_uri(path) or placeholder_data_uri(kind)


def save_uploaded_file(uploaded_file, folder):
    if uploaded_file is None:
        return None

    suffix = Path(uploaded_file.name).suffix or ".png"
    file_name = f"{uuid.uuid4().hex}{suffix}"
    file_path = Path(folder) / file_name
    try:
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        return str(file_path).replace("\\", "/")
    except OSError as exc:
        st.error(f"图片保存失败：{exc}")
        return None


def read_sql(sql, params=None):
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute(sql, params or ())
            rows = cursor.fetchall()
        return pd.DataFrame(rows)
    except Exception as exc:
        st.error(f"数据库读取失败：{exc}")
        return pd.DataFrame()
    finally:
        if conn:
            conn.close()


def execute_sql(sql, params=None):
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute(sql, params or ())
        conn.commit()
        return True, None
    except Exception as exc:
        if conn:
            conn.rollback()
        return False, exc
    finally:
        if conn:
            conn.close()


def login(username, password):
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT user_id, username, role, avatar_path
                FROM `user`
                WHERE username=%s AND password=%s
                """,
                (username, password),
            )
            return cursor.fetchone()
    except Exception as exc:
        st.error(f"登录失败：{exc}")
        return None
    finally:
        if conn:
            conn.close()


def register_user(username, password, gender, phone, avatar_path):
    return execute_sql(
        """
        INSERT INTO `user`(username, password, gender, phone, avatar_path, role)
        VALUES (%s, %s, %s, %s, %s, 'user')
        """,
        (username, password, gender, phone, avatar_path),
    )


def add_comment(user_id, shop_id, dish_id, score, content):
    return execute_sql(
        """
        INSERT INTO `comment`(user_id, shop_id, dish_id, score, content)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (user_id, shop_id, dish_id, score, content),
    )


def add_favorite(user_id, shop_id=None, dish_id=None):
    if get_favorite_id(user_id, shop_id=shop_id, dish_id=dish_id):
        return False, "already_favorited"

    return execute_sql(
        """
        INSERT INTO favorite(user_id, shop_id, dish_id)
        VALUES (%s, %s, %s)
        """,
        (user_id, shop_id, dish_id),
    )


def get_favorite_id(user_id, shop_id=None, dish_id=None):
    if shop_id is not None:
        df = read_sql(
            """
            SELECT favorite_id
            FROM favorite
            WHERE user_id=%s AND shop_id=%s
            ORDER BY create_time DESC, favorite_id DESC
            LIMIT 1
            """,
            params=[user_id, shop_id],
        )
    elif dish_id is not None:
        df = read_sql(
            """
            SELECT favorite_id
            FROM favorite
            WHERE user_id=%s AND dish_id=%s
            ORDER BY create_time DESC, favorite_id DESC
            LIMIT 1
            """,
            params=[user_id, dish_id],
        )
    else:
        return None

    if df.empty:
        return None
    return int(df.iloc[0]["favorite_id"])


def remove_favorite(user_id, shop_id=None, dish_id=None):
    if shop_id is not None:
        return execute_sql(
            """
            DELETE FROM favorite
            WHERE user_id=%s AND shop_id=%s
            """,
            (user_id, shop_id),
        )
    if dish_id is not None:
        return execute_sql(
            """
            DELETE FROM favorite
            WHERE user_id=%s AND dish_id=%s
            """,
            (user_id, dish_id),
        )
    return False, "missing_target"


def get_shops(limit=None):
    limit_sql = f"LIMIT {int(limit)}" if limit else ""
    return read_sql(
        f"""
        SELECT
            s.shop_id,
            s.shop_name,
            s.location,
            s.category,
            s.avg_price,
            s.description,
            s.image_path,
            IFNULL(ROUND(AVG(c.score), 2), IFNULL(s.avg_score, 0)) AS avg_score,
            COUNT(c.comment_id) AS comment_count,
            COUNT(DISTINCT f.favorite_id) AS favorite_count
        FROM shop s
        LEFT JOIN `comment` c ON s.shop_id = c.shop_id
        LEFT JOIN favorite f ON s.shop_id = f.shop_id
        GROUP BY
            s.shop_id, s.shop_name, s.location, s.category,
            s.avg_price, s.description, s.image_path, s.avg_score
        ORDER BY avg_score DESC, favorite_count DESC, s.shop_id DESC
        {limit_sql}
        """
    )


def get_dishes(limit=None):
    limit_sql = f"LIMIT {int(limit)}" if limit else ""
    return read_sql(
        f"""
        SELECT
            d.dish_id,
            d.dish_name,
            d.price,
            d.taste,
            d.description,
            d.recommend_level,
            d.image_path,
            d.favorite_count,
            s.shop_id,
            s.shop_name
        FROM dish d
        JOIN shop s ON d.shop_id = s.shop_id
        ORDER BY d.recommend_level DESC, d.favorite_count DESC, d.dish_id DESC
        {limit_sql}
        """
    )


def get_latest_comments(limit=6):
    return read_sql(
        f"""
        SELECT
            c.comment_id,
            c.score,
            c.content,
            c.create_time,
            u.username,
            u.avatar_path,
            s.shop_name,
            d.dish_name
        FROM `comment` c
        JOIN `user` u ON c.user_id = u.user_id
        JOIN shop s ON c.shop_id = s.shop_id
        LEFT JOIN dish d ON c.dish_id = d.dish_id
        ORDER BY c.create_time DESC
        LIMIT {int(limit)}
        """
    )


def get_stats():
    df = read_sql(
        """
        SELECT
            (SELECT COUNT(*) FROM shop) AS shop_count,
            (SELECT COUNT(*) FROM dish) AS dish_count,
            (SELECT COUNT(*) FROM `comment`) AS comment_count,
            (SELECT COUNT(*) FROM favorite) AS favorite_count
        """
    )
    if df.empty:
        return dict(shop_count=0, dish_count=0, comment_count=0, favorite_count=0)
    return df.iloc[0].to_dict()


def get_user_favorites(user_id):
    shop_fav = read_sql(
        """
        SELECT
            MIN(f.favorite_id) AS favorite_id,
            MAX(f.create_time) AS create_time,
            s.shop_id,
            s.shop_name,
            s.location,
            s.category,
            s.avg_price,
            s.image_path,
            IFNULL(ROUND(AVG(c.score), 2), IFNULL(s.avg_score, 0)) AS avg_score,
            COUNT(DISTINCT c.comment_id) AS comment_count,
            COUNT(DISTINCT all_f.favorite_id) AS favorite_count
        FROM favorite f
        JOIN shop s ON f.shop_id = s.shop_id
        LEFT JOIN `comment` c ON s.shop_id = c.shop_id
        LEFT JOIN favorite all_f ON s.shop_id = all_f.shop_id
        WHERE f.user_id=%s AND f.shop_id IS NOT NULL
        GROUP BY
            s.shop_id, s.shop_name,
            s.location, s.category, s.avg_price, s.image_path, s.avg_score
        ORDER BY create_time DESC
        """,
        params=[user_id],
    )
    dish_fav = read_sql(
        """
        SELECT
            MIN(f.favorite_id) AS favorite_id,
            MAX(f.create_time) AS create_time,
            d.dish_id,
            d.dish_name,
            d.price,
            d.taste,
            d.recommend_level,
            d.image_path,
            d.favorite_count,
            s.shop_name
        FROM favorite f
        JOIN dish d ON f.dish_id = d.dish_id
        JOIN shop s ON d.shop_id = s.shop_id
        WHERE f.user_id=%s AND f.dish_id IS NOT NULL
        GROUP BY
            d.dish_id, d.dish_name, d.price, d.taste,
            d.recommend_level, d.image_path, d.favorite_count, s.shop_name
        ORDER BY create_time DESC
        """,
        params=[user_id],
    )
    return shop_fav, dish_fav


def section_title(icon, text):
    st.markdown(
        f"""
        <div class="section-title">
            <span class="dot"></span><span>{icon} {text}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty(text):
    st.markdown(f'<div class="empty-box">{text}</div>', unsafe_allow_html=True)


def render_shop_card(row, key_prefix="shop", unique_suffix=None, favorite_mode=False):
    shop_id = int(row["shop_id"])
    suffix = unique_suffix if unique_suffix is not None else shop_id
    st.markdown(
        f"""
        <div class="food-card">
            <img class="card-img" src="{img_src(row.get('image_path'), 'shop')}" alt="{safe_text(row.get('shop_name'))}">
            <div class="card-body">
                <div class="card-title">🏫 {safe_text(row.get('shop_name'), '未命名店铺')}</div>
                <div class="meta">
                    <span class="stars">★ {safe_text(row.get('avg_score'), '0')}</span>
                    &nbsp;·&nbsp; 📍 {safe_text(row.get('location'), '重邮校园')}
                    <br>💰 人均 {money(row.get('avg_price'))}
                    <br>🍡 {safe_text(row.get('category'), '校园美食')}
                </div>
                <span class="pill">收藏 {safe_text(row.get('favorite_count'), '0')} · 评论 {safe_text(row.get('comment_count'), '0')}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    user = st.session_state.user
    if not user:
        if st.button("💗 收藏店铺", key=f"{key_prefix}_fav_shop_{suffix}"):
            st.warning("请先登录后再收藏店铺")
        return

    already_favorited = get_favorite_id(user["user_id"], shop_id=shop_id) is not None
    if favorite_mode or already_favorited:
        st.info("已收藏这家店啦")
        if st.button("取消收藏店铺", key=f"{key_prefix}_unfav_shop_{suffix}"):
            ok, exc = remove_favorite(user["user_id"], shop_id=shop_id)
            if ok:
                st.success("已取消收藏这家店。")
                st.rerun()
            else:
                st.error(f"取消收藏失败：{exc}")
        return

    if st.button("💗 收藏店铺", key=f"{key_prefix}_fav_shop_{suffix}"):
        ok, exc = add_favorite(user["user_id"], shop_id=shop_id)
        if ok:
            st.success("收藏成功，今天也要好好吃饭呀！")
            st.rerun()
        else:
            if exc == "already_favorited":
                st.info("您已收藏这家店啦。")
            else:
                st.error(f"收藏失败：{exc}")


def render_dish_card(row, key_prefix="dish", unique_suffix=None, favorite_mode=False):
    dish_id = int(row["dish_id"])
    suffix = unique_suffix if unique_suffix is not None else dish_id
    st.markdown(
        f"""
        <div class="food-card">
            <img class="card-img" src="{img_src(row.get('image_path'), 'dish')}" alt="{safe_text(row.get('dish_name'))}">
            <div class="card-body">
                <div class="card-title">🍱 {safe_text(row.get('dish_name'), '未命名菜品')}</div>
                <div class="meta">
                    🏪 {safe_text(row.get('shop_name'), '未知店铺')}
                    <br>💰 {money(row.get('price'))}
                    <br><span class="stars">{stars(row.get('recommend_level'))}</span>
                    &nbsp;推荐指数 {safe_text(row.get('recommend_level'), '0')}
                </div>
                <span class="pill">口味：{safe_text(row.get('taste'), '暂无')}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    user = st.session_state.user
    if not user:
        if st.button("💗 收藏菜品", key=f"{key_prefix}_fav_dish_{suffix}"):
            st.warning("请先登录后再收藏菜品")
        return

    already_favorited = get_favorite_id(user["user_id"], dish_id=dish_id) is not None
    if favorite_mode or already_favorited:
        st.info("已收藏这份美食啦")
        if st.button("取消收藏菜品", key=f"{key_prefix}_unfav_dish_{suffix}"):
            ok, exc = remove_favorite(user["user_id"], dish_id=dish_id)
            if ok:
                st.success("已取消收藏这份美食。")
                st.rerun()
            else:
                st.error(f"取消收藏失败：{exc}")
        return

    if st.button("💗 收藏菜品", key=f"{key_prefix}_fav_dish_{suffix}"):
        ok, exc = add_favorite(user["user_id"], dish_id=dish_id)
        if ok:
            st.success("收藏成功，菜单灵感又多一份！")
            st.rerun()
        else:
            if exc == "already_favorited":
                st.info("您已收藏这份美食啦。")
            else:
                st.error(f"收藏失败：{exc}")


def render_comment_card(row):
    avatar = img_src(row.get("avatar_path"), "avatar")
    dish = safe_text(row.get("dish_name"), "未指定菜品")
    shop = safe_text(row.get("shop_name"), "未知店铺")
    st.markdown(
        f"""
        <div class="comment-card">
            <div class="comment-head">
                <img class="avatar" src="{avatar}" alt="avatar">
                <div>
                    <div class="comment-user">{safe_text(row.get('username'), '匿名同学')}</div>
                    <div class="comment-time">{safe_text(row.get('create_time'))} · {shop} · {dish}</div>
                </div>
            </div>
            <div class="stars">{stars(row.get('score'))} <span style="color:#FFB84D;">{safe_text(row.get('score'), '0')}分</span></div>
            <p class="comment-text">{safe_text(row.get('content'), '这个同学还没有写评价内容。')}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stats_cards(stats):
    items = [
        ("stat-pink", "🏫 店铺总数", stats.get("shop_count", 0)),
        ("stat-blue", "🍱 菜品总数", stats.get("dish_count", 0)),
        ("stat-yellow", "⭐ 评论总数", stats.get("comment_count", 0)),
        ("stat-mint", "💗 收藏总数", stats.get("favorite_count", 0)),
    ]
    cards = "".join(
        f'<div class="stat-card {cls}">'
        f'<div class="stat-label">{label}</div>'
        f'<div class="stat-value">{int(value or 0)}</div>'
        f'</div>'
        for cls, label, value in items
    )
    st.markdown(f'<div class="stats-grid">{cards}</div>', unsafe_allow_html=True)


def render_rank_panel(df, name_col, value_col, value_suffix="", meta_cols=None, max_value=None):
    meta_cols = meta_cols or []
    if df.empty:
        render_empty("暂无排行数据。")
        return

    values = pd.to_numeric(df[value_col], errors="coerce").fillna(0)
    max_ref = float(max_value or values.max() or 1)
    rows = []
    for _, row in df.iterrows():
        name = html.escape(str(row.get(name_col, "未命名")))
        value = pd.to_numeric(row.get(value_col, 0), errors="coerce")
        value = 0 if pd.isna(value) else float(value)
        percent = max(4, min(100, int(value / max_ref * 100))) if max_ref else 4
        value_text = f"{value:g}{value_suffix}"
        meta_text = " · ".join(
            f"{label}{html.escape(str(row.get(col, 0)))}"
            for col, label in meta_cols
        )
        meta_html = f'<div class="rank-meta">{meta_text}</div>' if meta_text else ""
        rows.append(
            f'<div class="rank-item">'
            f'<div class="rank-row">'
            f'<div><div class="rank-name">{name}</div>{meta_html}</div>'
            f'<div class="rank-value">{value_text}</div>'
            f'</div>'
            f'<div class="rank-track"><div class="rank-fill" style="width:{percent}%"></div></div>'
            f'</div>'
        )
    st.markdown(f'<div class="rank-panel">{"".join(rows)}</div>', unsafe_allow_html=True)


def render_dish_rank_cards(df):
    if df.empty:
        render_empty("暂无菜品排行数据。")
        return

    max_level = float(pd.to_numeric(df["recommend_level"], errors="coerce").fillna(0).max() or 5)
    cards = []
    for idx, (_, row) in enumerate(df.iterrows(), start=1):
        name = html.escape(str(row.get("dish_name", "未命名菜品")))
        shop_name = html.escape(str(row.get("shop_name", "未知店铺")))
        level = pd.to_numeric(row.get("recommend_level", 0), errors="coerce")
        favorites = pd.to_numeric(row.get("favorite_count", 0), errors="coerce")
        price = pd.to_numeric(row.get("price", 0), errors="coerce")
        level = 0 if pd.isna(level) else float(level)
        favorites = 0 if pd.isna(favorites) else int(favorites)
        price = 0 if pd.isna(price) else float(price)
        percent = max(4, min(100, int(level / max_level * 100))) if max_level else 4
        cards.append(
            f'<div class="dish-rank-card">'
            f'<div class="dish-title">#{idx} {name}</div>'
            f'<div class="dish-info">🏫 所属店铺：{shop_name}<br>⭐ 推荐指数：{level:g} / 5<br>💗 收藏次数：{favorites}<br>💰 价格：{price:g} 元</div>'
            f'<div class="rank-track" style="margin-top:.75rem;"><div class="rank-fill" style="width:{percent}%"></div></div>'
            f'</div>'
        )
    st.markdown(f'<div class="dish-rank-grid">{"".join(cards)}</div>', unsafe_allow_html=True)


def render_hero():
    st.markdown(
        """
        <div class="hero">
            <div class="hero-content">
                <div class="hero-kicker">CQUPT · Campus Food</div>
                <div class="hero-title">重邮校园美食推荐与评价系统</div>
                <div class="hero-en">CQUPT Campus Food Guide</div>
                <div class="hero-slogan">发现重邮好吃的每一餐，把食堂、店铺和小确幸装进口袋。</div>
                <div class="hero-badges">
                    <span class="badge">🌸 校园风</span>
                    <span class="badge">🍓 美食评价</span>
                    <span class="badge">💗 收藏心愿单</span>
                    <span class="badge">☁️ 今日吃什么</span>
                </div>
            </div>
            <div class="campus-silhouette" aria-hidden="true">
                <svg viewBox="0 0 920 170" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMax meet">
                    <g fill="currentColor">
                        <rect x="0" y="145" width="920" height="25" rx="8"/>
                        <rect x="38" y="110" width="118" height="35" rx="8"/>
                        <rect x="58" y="84" width="78" height="28" rx="8"/>
                        <path d="M72 84 L97 58 L122 84 Z"/>
                        <rect x="72" y="119" width="12" height="26" rx="3"/>
                        <rect x="94" y="119" width="12" height="26" rx="3"/>
                        <rect x="116" y="119" width="12" height="26" rx="3"/>

                        <rect x="190" y="88" width="88" height="57" rx="10"/>
                        <rect x="208" y="58" width="52" height="34" rx="8"/>
                        <path d="M198 88 L234 48 L270 88 Z"/>
                        <rect x="215" y="105" width="12" height="40" rx="3"/>
                        <rect x="241" y="105" width="12" height="40" rx="3"/>

                        <rect x="320" y="67" width="280" height="78" rx="14"/>
                        <rect x="345" y="88" width="28" height="57" rx="5"/>
                        <rect x="390" y="88" width="28" height="57" rx="5"/>
                        <rect x="435" y="88" width="28" height="57" rx="5"/>
                        <rect x="480" y="88" width="28" height="57" rx="5"/>
                        <rect x="525" y="88" width="28" height="57" rx="5"/>
                        <path d="M320 67 L460 22 L600 67 Z"/>
                        <rect x="438" y="112" width="44" height="33" rx="18"/>

                        <rect x="642" y="88" width="88" height="57" rx="10"/>
                        <rect x="660" y="58" width="52" height="34" rx="8"/>
                        <path d="M650 88 L686 48 L722 88 Z"/>
                        <rect x="674" y="105" width="12" height="40" rx="3"/>
                        <rect x="700" y="105" width="12" height="40" rx="3"/>

                        <rect x="764" y="112" width="118" height="33" rx="8"/>
                        <rect x="785" y="88" width="76" height="27" rx="8"/>
                        <path d="M795 88 L823 58 L851 88 Z"/>
                        <rect x="798" y="121" width="12" height="24" rx="3"/>
                        <rect x="820" y="121" width="12" height="24" rx="3"/>
                        <rect x="842" y="121" width="12" height="24" rx="3"/>

                        <circle cx="166" cy="133" r="15"/>
                        <rect x="162" y="133" width="8" height="17" rx="3"/>
                        <circle cx="750" cy="132" r="14"/>
                        <rect x="746" y="132" width="8" height="18" rx="3"/>
                    </g>
                </svg>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ======================
# Session
# ======================

if "user" not in st.session_state:
    st.session_state.user = None
if "menu" not in st.session_state:
    st.session_state.menu = "首页"


# ======================
# Sidebar
# ======================

with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="brand-logo"><span>CQ</span><span>CQUPT<br>重邮·美食</span></div>
            <div class="brand-subtitle">粉色校园食光地图，记录每一家好吃的小店和每一次幸福干饭。</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.user:
        user = st.session_state.user
        st.markdown('<div class="login-card">', unsafe_allow_html=True)
        st.success(f"已登录：{user['username']}")
        st.caption(f"角色：{user.get('role', 'user')}")
        avatar_path = existing_path(user.get("avatar_path"))
        if avatar_path:
            st.image(avatar_path, width=94)
        if st.button("退出登录"):
            st.session_state.user = None
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown('<div class="login-card">欢迎来到重邮美食小站，请先登录或注册。</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-nav-title">页面导航 MENU</div>', unsafe_allow_html=True)
    menu_items = [
        ("首页", "🏠 首页"),
        ("店铺浏览", "🏫 店铺浏览"),
        ("菜品浏览", "🍱 菜品浏览"),
        ("我的收藏", "💗 我的收藏"),
        ("发布评论", "✍️ 发布评论"),
        ("数据统计", "📊 数据统计"),
        ("个人中心", "🎀 个人中心"),
    ]
    for value, label in menu_items:
        if st.session_state.menu == value:
            st.markdown(
                f'<div class="nav-active"><span class="nav-dot"></span><span>{label}</span></div>',
                unsafe_allow_html=True,
            )
            continue

        if st.button(label, key=f"nav_{value}", use_container_width=True):
            st.session_state.menu = value
            st.rerun()

    menu = st.session_state.menu


# ======================
# Pages
# ======================

if menu == "首页":
    render_hero()
    stats = get_stats()

    section_title("🔥", "热门店铺推荐")
    shops = get_shops(limit=4)
    if shops.empty:
        render_empty("还没有店铺数据，先去个人中心添加第一家校园美食店吧。")
    else:
        cols = st.columns(4)
        for idx, (_, row) in enumerate(shops.iterrows()):
            with cols[idx % 4]:
                render_shop_card(row, key_prefix="home")

    section_title("🍱", "人气菜品")
    dishes = get_dishes(limit=4)
    if dishes.empty:
        render_empty("还没有菜品数据，等一份热气腾腾的新菜上架。")
    else:
        cols = st.columns(4)
        for idx, (_, row) in enumerate(dishes.iterrows()):
            with cols[idx % 4]:
                render_dish_card(row, key_prefix="home")

    left, right = st.columns([1.45, 1])
    with left:
        section_title("💬", "最新评论")
        comments = get_latest_comments(limit=4)
        if comments.empty:
            render_empty("还没有同学留言，第一条评价等你来写。")
        else:
            for _, row in comments.iterrows():
                render_comment_card(row)

    with right:
        section_title("📊", "数据统计")
        render_stats_cards(stats)


elif menu == "店铺浏览":
    render_hero()
    section_title("🏫", "店铺浏览")
    shops = get_shops()

    col_a, col_b, col_c = st.columns([2, 1, 1])
    keyword = col_a.text_input("搜索店铺", placeholder="输入店铺名、位置或分类")
    category = col_b.selectbox("分类", ["全部"] + sorted([x for x in shops.get("category", pd.Series(dtype=str)).dropna().unique()]))
    min_score = col_c.slider("最低评分", 0.0, 5.0, 0.0, 0.5)

    if not shops.empty:
        if keyword:
            mask = (
                shops["shop_name"].astype(str).str.contains(keyword, case=False, na=False)
                | shops["location"].astype(str).str.contains(keyword, case=False, na=False)
                | shops["category"].astype(str).str.contains(keyword, case=False, na=False)
            )
            shops = shops[mask]
        if category != "全部":
            shops = shops[shops["category"] == category]
        shops = shops[pd.to_numeric(shops["avg_score"], errors="coerce").fillna(0) >= min_score]

    if shops.empty:
        render_empty("没有找到符合条件的店铺，换个关键词试试。")
    else:
        cols = st.columns(3)
        for idx, (_, row) in enumerate(shops.iterrows()):
            with cols[idx % 3]:
                render_shop_card(row, key_prefix="browse")


elif menu == "菜品浏览":
    render_hero()
    section_title("🍱", "菜品浏览")
    dishes = get_dishes()

    col_a, col_b, col_c = st.columns([2, 1, 1])
    keyword = col_a.text_input("搜索菜品", placeholder="输入菜品名、店铺或口味")
    taste = col_b.selectbox("口味", ["全部"] + sorted([x for x in dishes.get("taste", pd.Series(dtype=str)).dropna().unique()]))
    min_level = col_c.slider("最低推荐指数", 0, 5, 0)

    if not dishes.empty:
        if keyword:
            mask = (
                dishes["dish_name"].astype(str).str.contains(keyword, case=False, na=False)
                | dishes["shop_name"].astype(str).str.contains(keyword, case=False, na=False)
                | dishes["taste"].astype(str).str.contains(keyword, case=False, na=False)
            )
            dishes = dishes[mask]
        if taste != "全部":
            dishes = dishes[dishes["taste"] == taste]
        dishes = dishes[pd.to_numeric(dishes["recommend_level"], errors="coerce").fillna(0) >= min_level]

    if dishes.empty:
        render_empty("没有找到符合条件的菜品，可能今天适合随缘点餐。")
    else:
        cols = st.columns(3)
        for idx, (_, row) in enumerate(dishes.iterrows()):
            with cols[idx % 3]:
                render_dish_card(row, key_prefix="browse")


elif menu == "我的收藏":
    render_hero()
    section_title("💗", "我的收藏")
    if not st.session_state.user:
        st.warning("请先登录后查看收藏。")
    else:
        shop_fav, dish_fav = get_user_favorites(st.session_state.user["user_id"])

        st.markdown("### 收藏的店铺")
        if shop_fav.empty:
            render_empty("你还没有收藏店铺。看到心动的小店就点亮小心心吧。")
        else:
            cols = st.columns(3)
            for idx, (_, row) in enumerate(shop_fav.iterrows()):
                with cols[idx % 3]:
                    render_shop_card(
                        row,
                        key_prefix="mine",
                        unique_suffix=row.get("favorite_id", f"shop_{idx}"),
                        favorite_mode=True,
                    )

        st.markdown("### 收藏的菜品")
        if dish_fav.empty:
            render_empty("你还没有收藏菜品。下一口喜欢就留住它。")
        else:
            cols = st.columns(3)
            for idx, (_, row) in enumerate(dish_fav.iterrows()):
                with cols[idx % 3]:
                    render_dish_card(
                        row,
                        key_prefix="mine",
                        unique_suffix=row.get("favorite_id", f"dish_{idx}"),
                        favorite_mode=True,
                    )


elif menu == "发布评论":
    render_hero()
    section_title("✍️", "发布评论")

    if not st.session_state.user:
        st.warning("请先登录后再发布评论。")
    else:
        shops = get_shops()
        dishes = get_dishes()
        if shops.empty:
            render_empty("暂无店铺可评价。")
        else:
            with st.form("comment_form", clear_on_submit=True):
                st.markdown('<div class="soft-panel">', unsafe_allow_html=True)
                shop_options = dict(zip(shops["shop_name"], shops["shop_id"]))
                selected_shop = st.selectbox("选择店铺", list(shop_options.keys()))

                shop_id = int(shop_options[selected_shop])
                shop_dishes = dishes[dishes["shop_id"] == shop_id] if not dishes.empty else pd.DataFrame()
                dish_options = {"不指定菜品": None}
                if not shop_dishes.empty:
                    dish_options.update(dict(zip(shop_dishes["dish_name"], shop_dishes["dish_id"])))
                selected_dish = st.selectbox("选择菜品", list(dish_options.keys()))

                score = st.slider("评分", 1, 5, 5)
                content = st.text_area("评论内容", placeholder="例如：下课后来一份，快乐直接加满！")
                submitted = st.form_submit_button("发布评论")
                st.markdown("</div>", unsafe_allow_html=True)

            if submitted:
                if not content.strip():
                    st.warning("评论内容不能为空。")
                else:
                    ok, exc = add_comment(
                        user_id=st.session_state.user["user_id"],
                        shop_id=shop_id,
                        dish_id=dish_options[selected_dish],
                        score=score,
                        content=content.strip(),
                    )
                    if ok:
                        st.success("评论发布成功！感谢你贡献一份校园美食情报。")
                    else:
                        st.error(f"评论发布失败：{exc}")


elif menu == "数据统计":
    render_hero()
    section_title("📊", "数据统计")
    render_stats_cards(get_stats())

    left, right = st.columns(2)
    with left:
        section_title("⭐", "店铺评分排行")
        score_df = read_sql(
            """
            SELECT
                s.shop_name,
                IFNULL(ROUND(AVG(c.score), 2), IFNULL(s.avg_score, 0)) AS avg_score,
                COUNT(c.comment_id) AS comment_count
            FROM shop s
            LEFT JOIN `comment` c ON s.shop_id = c.shop_id
            GROUP BY s.shop_id, s.shop_name, s.avg_score
            ORDER BY avg_score DESC, comment_count DESC
            """
        )
        if score_df.empty:
            render_empty("暂无评分数据。")
        else:
            render_rank_panel(
                score_df,
                name_col="shop_name",
                value_col="avg_score",
                value_suffix=" 分",
                meta_cols=[("comment_count", "评论 ")],
                max_value=5,
            )

    with right:
        section_title("💗", "店铺收藏排行")
        fav_df = read_sql(
            """
            SELECT
                s.shop_name,
                COUNT(f.favorite_id) AS favorite_count
            FROM shop s
            LEFT JOIN favorite f ON s.shop_id = f.shop_id
            GROUP BY s.shop_id, s.shop_name
            ORDER BY favorite_count DESC
            """
        )
        if fav_df.empty:
            render_empty("暂无收藏数据。")
        else:
            render_rank_panel(
                fav_df,
                name_col="shop_name",
                value_col="favorite_count",
                value_suffix=" 次",
            )

    section_title("🍱", "菜品推荐指数排行")
    dish_rank = read_sql(
        """
        SELECT
            d.dish_name,
            s.shop_name,
            d.recommend_level,
            d.favorite_count,
            d.price
        FROM dish d
        JOIN shop s ON d.shop_id = s.shop_id
        ORDER BY d.recommend_level DESC, d.favorite_count DESC
        """
    )
    if dish_rank.empty:
        render_empty("暂无菜品排行数据。")
    else:
        render_dish_rank_cards(dish_rank)


elif menu == "个人中心":
    render_hero()
    section_title("🎀", "个人中心")

    tab_login, tab_register, tab_shop, tab_dish = st.tabs(["🔐 登录", "🌸 注册", "🏫 添加店铺", "🍱 添加菜品"])

    with tab_login:
        st.markdown("### 欢迎回来")
        username = st.text_input("用户名", placeholder="请输入你的用户名", key="login_username")
        password = st.text_input("密码", type="password", placeholder="请输入登录密码", key="login_password")
        if st.button("登录", key="login_btn"):
            if not username or not password:
                st.warning("请输入用户名和密码。")
            else:
                user = login(username, password)
                if user:
                    st.session_state.user = user
                    st.success("登录成功！")
                    st.rerun()
                else:
                    st.error("用户名或密码错误。")

    with tab_register:
        st.markdown("### 创建新账号")
        reg_username = st.text_input("用户名", placeholder="例如：重邮干饭人001", key="reg_username")
        reg_password = st.text_input("密码", type="password", placeholder="请设置登录密码", key="reg_password")
        gender = st.selectbox("性别", ["女", "男", "其他", "保密"])
        phone = st.text_input("手机号", placeholder="请输入手机号，可选填")
        avatar_file = st.file_uploader("上传头像", type=["jpg", "jpeg", "png"], key="avatar_upload")
        if st.button("注册", key="reg_btn"):
            if not reg_username or not reg_password:
                st.warning("用户名和密码不能为空。")
            else:
                avatar_path = save_uploaded_file(avatar_file, UPLOAD_AVATAR)
                ok, exc = register_user(reg_username, reg_password, gender, phone, avatar_path)
                if ok:
                    st.success("注册成功，请切换到登录页登录。")
                else:
                    st.error(f"注册失败：{exc}")

    with tab_shop:
        st.markdown("### 添加校园店铺")
        if not st.session_state.user:
            st.warning("请先登录后添加店铺。")
        else:
            with st.form("add_shop_form", clear_on_submit=True):
                shop_name = st.text_input("店铺名称", placeholder="例如：重邮小面、中心食堂冒菜窗口")
                location = st.text_input("店铺位置", placeholder="例如：中心食堂一楼 / 太极操场旁")
                category = st.selectbox("店铺类型", ["正餐", "快餐", "奶茶", "小吃", "面食", "甜品", "其他"])
                avg_price = st.number_input("人均价格", min_value=0.0, step=1.0, placeholder="请输入人均消费，例如：18")
                description = st.text_area("店铺简介", placeholder="写一点店铺特色，例如：下课高峰也很快，招牌猪蹄软糯入味。")
                shop_image = st.file_uploader("上传店铺图片", type=["jpg", "jpeg", "png"])
                submitted = st.form_submit_button("添加店铺")

            if submitted:
                if not shop_name:
                    st.warning("店铺名称不能为空。")
                else:
                    image_path = save_uploaded_file(shop_image, UPLOAD_SHOP)
                    ok, exc = execute_sql(
                        """
                        INSERT INTO shop(shop_name, location, category, avg_price, description, image_path)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (shop_name, location, category, avg_price, description, image_path),
                    )
                    if ok:
                        st.success("店铺添加成功。")
                    else:
                        st.error(f"店铺添加失败：{exc}")

    with tab_dish:
        st.markdown("### 添加人气菜品")
        if not st.session_state.user:
            st.warning("请先登录后添加菜品。")
        else:
            shops = get_shops()
            if shops.empty:
                render_empty("请先添加店铺，再添加菜品。")
            else:
                shop_options = dict(zip(shops["shop_name"], shops["shop_id"]))
                with st.form("add_dish_form", clear_on_submit=True):
                    selected_shop = st.selectbox("所属店铺", list(shop_options.keys()))
                    dish_name = st.text_input("菜品名称", placeholder="例如：蜜汁猪蹄饭、香辣鸡腿饭")
                    price = st.number_input("菜品价格", min_value=0.0, step=1.0, placeholder="请输入菜品价格，例如：16")
                    taste = st.selectbox("口味", ["咸香", "香辣", "甜", "清淡", "麻辣", "酸甜", "其他"])
                    description = st.text_area("菜品描述", placeholder="写一点口感和推荐理由，例如：猪蹄软糯，酱汁拌饭很香。")
                    recommend_level = st.slider("推荐指数", 1, 5, 5)
                    dish_image = st.file_uploader("上传菜品图片", type=["jpg", "jpeg", "png"])
                    submitted = st.form_submit_button("添加菜品")

                if submitted:
                    if not dish_name:
                        st.warning("菜品名称不能为空。")
                    else:
                        image_path = save_uploaded_file(dish_image, UPLOAD_DISH)
                        ok, exc = execute_sql(
                            """
                            INSERT INTO dish(shop_id, dish_name, price, taste, description, recommend_level, image_path)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                            """,
                            (
                                int(shop_options[selected_shop]),
                                dish_name,
                                price,
                                taste,
                                description,
                                recommend_level,
                                image_path,
                            ),
                        )
                        if ok:
                            st.success("菜品添加成功。")
                        else:
                            st.error(f"菜品添加失败：{exc}")
