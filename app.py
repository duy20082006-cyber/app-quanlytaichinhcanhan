
import streamlit as st
import pandas as pd
import numpy as np
import io
from datetime import date, datetime
import calendar

# =====================================================
# 1. CẤU HÌNH ỨNG DỤNG
# =====================================================

st.set_page_config(
    page_title="FINORA | Personal Finance",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 2. GIAO DIỆN
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Be Vietnam Pro', sans-serif;
}
.stApp {
    background-color: #F5F7FA;
}
[data-testid="stSidebar"] {
    background-color: #101D2D;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
.main-title {
    color: #142C43;
    font-size: 32px;
    font-weight: 800;
}
.subtitle {
    color: #718096;
    font-size: 14px;
}
.metric-card {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #E8EDF2;
}
.metric-label {
    color: #718096;
    font-size: 13px;
}
.metric-value {
    color: #142C43;
    font-size: 25px;
    font-weight: 800;
}
.section-title {
    color: #142C43;
    font-weight: 700;
    font-size: 20px;
}
div.stButton > button {
    border-radius: 9px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. KHỞI TẠO DỮ LIỆU PHIÊN
# =====================================================

def init_state():
    if "transactions" not in st.session_state:
        st.session_state.transactions = pd.DataFrame(columns=[
            "Ngày", "Loại", "Danh mục", "Mô tả", "Số tiền"
        ])

    if "profile" not in st.session_state:
        st.session_state.profile = {
            "name": "",
            "age": 22,
            "job": "Sinh viên",
            "income": 0,
            "fixed_expense": 0,
            "savings": 0,
            "goal": 0
        }

    if "budget" not in st.session_state:
        st.session_state.budget = {}

    if "invoices" not in st.session_state:
        st.session_state.invoices = []


init_state()


# =====================================================
# 4. HÀM HỖ TRỢ
# =====================================================

def vnd(value):
    return f"{value:,.0f} ₫".replace(",", ".")


def metric_card(title, value, description=""):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{title}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-label">{description}</div>
    </div>
    """, unsafe_allow_html=True)


def get_transactions():
    return st.session_state.transactions.copy()


def get_month_transactions():
    df = get_transactions()

    if df.empty:
        return df

    df["Ngày"] = pd.to_datetime(df["Ngày"])

    now = pd.Timestamp.today()

    return df[
        (df["Ngày"].dt.month == now.month) &
        (df["Ngày"].dt.year == now.year)
    ]


def calculate_finance():
    df = get_month_transactions()

    if df.empty:
        return 0, 0, 0

    income = df.loc[df["Loại"] == "Thu nhập", "Số tiền"].sum()
    expense = df.loc[df["Loại"] == "Chi tiêu", "Số tiền"].sum()

    balance = income - expense

    return income, expense, balance


def add_transaction(day, kind, category, description, amount):
    new_data = pd.DataFrame([{
        "Ngày": day,
        "Loại": kind,
        "Danh mục": category,
        "Mô tả": description,
        "Số tiền": float(amount)
    }])

    st.session_state.transactions = pd.concat(
        [st.session_state.transactions, new_data],
        ignore_index=True
    )


def download_csv(df, filename="finora_transactions.csv"):
    output = df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        "📥 Tải xuống CSV",
        data=output,
        file_name=filename,
        mime="text/csv",
        use_container_width=True
    )


# =====================================================
# 5. SIDEBAR - ĐIỀU HƯỚNG
# =====================================================

st.sidebar.markdown("""
<div style="text-align:center;padding:20px 0;">
    <h1 style="color:#55D6A5;font-size:34px;">FINORA</h1>
    <p style="font-size:12px;color:#AAB8C8;">
        PERSONAL FINANCE MANAGEMENT
    </p>
</div>
""", unsafe_allow_html=True)

menu = st.sidebar.radio(
    "MENU",
    [
        "🏠 Tổng quan",
        "👤 Hồ sơ cá nhân",
        "💳 Quản lý thu chi",
        "📊 Ngân sách",
        "🧮 Công cụ tài chính",
        "📁 Lịch sử giao dịch"
    ]
)

st.sidebar.divider()

st.sidebar.caption("FINORA v1.0 | Personal Finance")


# =====================================================
# 6. TRANG TỔNG QUAN
# =====================================================

if menu == "🏠 Tổng quan":

    st.markdown('<div class="main-title">Tổng quan tài chính</div>',
                unsafe_allow_html=True)

    st.markdown(
        '<div class="subtitle">Theo dõi sức khỏe tài chính cá nhân của bạn.</div>',
        unsafe_allow_html=True
    )

    profile = st.session_state.profile

    if not profile["name"]:
        st.warning(
            "Bạn chưa thiết lập hồ sơ cá nhân. "
            "Hãy vào mục Hồ sơ cá nhân để bắt đầu."
        )

    income, expense, balance = calculate_finance()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        metric_card("TỔNG THU NHẬP", vnd(income), "Trong tháng")

    with col2:
        metric_card("TỔNG CHI TIÊU", vnd(expense), "Trong tháng")

    with col3:
        metric_card("SỐ DƯ", vnd(balance), "Thu nhập - Chi tiêu")

    with col4:
        saving_rate = income and (balance / income * 100) or 0
        metric_card("TỶ LỆ TIẾT KIỆM", f"{saving_rate:.1f}%", "Trong tháng")

    st.write("")

    col_left, col_right = st.columns(2)

    df = get_month_transactions()

    with col_left:
        st.markdown("### Cơ cấu thu chi")

        if not df.empty:
            chart_df = df.groupby("Loại")["Số tiền"].sum()
            st.bar_chart(chart_df)
        else:
            st.info("Chưa có dữ liệu thu chi trong tháng.")

    with col_right:
        st.markdown("### Chi tiêu theo danh mục")

        if not df.empty:
            expense_df = df[df["Loại"] == "Chi tiêu"]

            if not expense_df.empty:
                category_df = expense_df.groupby(
                    "Danh mục"
                )["Số tiền"].sum()

                st.bar_chart(category_df)
            else:
                st.info("Chưa có khoản chi tiêu.")
        else:
            st.info("Chưa có dữ liệu.")

    st.markdown("### Giao dịch gần đây")

    all_df = get_transactions()

    if not all_df.empty:
        st.dataframe(
            all_df.tail(5).iloc[::-1],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Hãy thêm giao dịch đầu tiên của bạn.")


# =====================================================
# 7. HỒ SƠ CÁ NHÂN
# =====================================================

elif menu == "👤 Hồ sơ cá nhân":

    st.markdown('<div class="main-title">Hồ sơ tài chính cá nhân</div>',
                unsafe_allow_html=True)

    st.write(
        "Khai báo thông tin cơ bản để FINORA hỗ trợ "
        "xây dựng kế hoạch tài chính phù hợp."
    )

    p = st.session_state.profile

    with st.form("profile_form"):

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input(
                "Họ và tên",
                value=p["name"]
            )

            age = st.number_input(
                "Tuổi",
                min_value=15,
                max_value=100,
                value=int(p["age"])
            )

            job = st.selectbox(
                "Nghề nghiệp",
                ["Sinh viên", "Nhân viên văn phòng",
                 "Freelancer", "Kinh doanh", "Khác"],
                index=[
                    "Sinh viên", "Nhân viên văn phòng",
                    "Freelancer", "Kinh doanh", "Khác"
                ].index(p["job"])
                if p["job"] in [
                    "Sinh viên", "Nhân viên văn phòng",
                    "Freelancer", "Kinh doanh", "Khác"
                ] else 0
            )

        with col2:
            income_profile = st.number_input(
                "Thu nhập dự kiến hàng tháng (VNĐ)",
                min_value=0,
                value=int(p["income"]),
                step=500000
            )

            fixed_expense = st.number_input(
                "Chi phí cố định hàng tháng (VNĐ)",
                min_value=0,
                value=int(p["fixed_expense"]),
                step=500000
            )

            savings = st.number_input(
                "Tiền tiết kiệm hiện có (VNĐ)",
                min_value=0,
                value=int(p["savings"]),
                step=500000
            )

        goal = st.number_input(
            "Mục tiêu tài chính (VNĐ)",
            min_value=0,
            value=int(p["goal"]),
            step=1000000
        )

        submitted = st.form_submit_button(
            "💾 Lưu hồ sơ",
            use_container_width=True
        )

        if submitted:
            st.session_state.profile = {
                "name": name,
                "age": age,
                "job": job,
                "income": income_profile,
                "fixed_expense": fixed_expense,
                "savings": savings,
                "goal": goal
            }

            st.success("Đã cập nhật hồ sơ cá nhân!")
            st.rerun()

    st.divider()

    st.markdown("### Thông tin tài chính đã khai báo")

    p = st.session_state.profile

    a, b, c = st.columns(3)

    with a:
        metric_card("THU NHẬP DỰ KIẾN", vnd(p["income"]))

    with b:
        metric_card("CHI PHÍ CỐ ĐỊNH", vnd(p["fixed_expense"]))

    with c:
        metric_card("TIẾT KIỆM HIỆN CÓ", vnd(p["savings"]))

    available = p["income"] - p["fixed_expense"]

    st.info(
        f"Số tiền còn lại dự kiến sau chi phí cố định: "
        f"**{vnd(available)}**"
    )


# =====================================================
# 8. QUẢN LÝ THU CHI
# =====================================================

elif menu == "💳 Quản lý thu chi":

    st.markdown('<div class="main-title">Quản lý thu chi</div>',
                unsafe_allow_html=True)

    st.write("Ghi nhận và phân loại các giao dịch cá nhân.")

    with st.form("transaction_form"):

        col1, col2 = st.columns(2)

        with col1:
            day = st.date_input("Ngày giao dịch", value=date.today())

            kind = st.selectbox(
                "Loại giao dịch",
                ["Thu nhập", "Chi tiêu"]
            )

            category = st.selectbox(
                "Danh mục",
                [
                    "Lương",
                    "Freelancer",
                    "Kinh doanh",
                    "Ăn uống",
                    "Di chuyển",
                    "Nhà ở",
                    "Giáo dục",
                    "Mua sắm",
                    "Giải trí",
                    "Sức khỏe",
                    "Hóa đơn",
                    "Tiết kiệm",
                    "Khác"
                ]
            )

        with col2:
            description = st.text_input("Mô tả giao dịch")

            amount = st.number_input(
                "Số tiền (VNĐ)",
                min_value=0,
                step=10000
            )

        submit = st.form_submit_button(
            "➕ Thêm giao dịch",
            use_container_width=True
        )

        if submit:
            if amount <= 0:
                st.error("Vui lòng nhập số tiền lớn hơn 0.")
            else:
                add_transaction(
                    day, kind, category, description, amount
                )
                st.success("Thêm giao dịch thành công!")
                st.rerun()

    st.divider()

    st.markdown("### Danh sách giao dịch")

    df = get_transactions()

    if not df.empty:
        st.dataframe(df, use_container_width=True, hide_index=True)
        download_csv(df)

        if st.button("🗑️ Xóa toàn bộ giao dịch"):
            st.session_state.transactions = pd.DataFrame(
                columns=["Ngày", "Loại", "Danh mục", "Mô tả", "Số tiền"]
            )
            st.rerun()
    else:
        st.info("Chưa có giao dịch nào.")


# =====================================================
# 9. QUẢN LÝ NGÂN SÁCH
# =====================================================

elif menu == "📊 Ngân sách":

    st.markdown('<div class="main-title">Quản lý ngân sách</div>',
                unsafe_allow_html=True)

    st.write(
        "Thiết lập giới hạn chi tiêu và theo dõi số tiền còn lại."
    )

    categories = [
        "Ăn uống",
        "Di chuyển",
        "Nhà ở",
        "Giáo dục",
        "Mua sắm",
        "Giải trí",
        "Sức khỏe",
        "Hóa đơn",
        "Khác"
    ]

    st.markdown("### Thiết lập ngân sách")

    with st.form("budget_form"):

        category = st.selectbox(
            "Danh mục ngân sách",
            categories
        )

        amount = st.number_input(
            "Ngân sách giới hạn (VNĐ)",
            min_value=0,
            step=100000
        )

        submit = st.form_submit_button(
            "Lưu ngân sách",
            use_container_width=True
        )

        if submit:
            if amount > 0:
                st.session_state.budget[category] = amount
                st.success("Đã cập nhật ngân sách!")
                st.rerun()
            else:
                st.error("Ngân sách phải lớn hơn 0.")

    st.divider()

    st.markdown("### Theo dõi ngân sách")

    df = get_month_transactions()

    if not st.session_state.budget:
        st.info("Bạn chưa thiết lập ngân sách.")
    else:
        for cat, limit in st.session_state.budget.items():

            if not df.empty:
                spent = df[
                    (df["Loại"] == "Chi tiêu") &
                    (df["Danh mục"] == cat)
                ]["Số tiền"].sum()
            else:
                spent = 0

            remaining = limit - spent
            percent = spent / limit if limit > 0 else 0

            st.markdown(f"**{cat}**")

            st.progress(min(percent, 1.0))

            col1, col2, col3 = st.columns(3)

            col1.metric("Ngân sách", vnd(limit))
            col2.metric("Đã chi", vnd(spent))
            col3.metric("Còn lại", vnd(remaining))

            if spent > limit:
                st.error(f"Bạn đã vượt ngân sách {vnd(spent-limit)}.")
            elif percent >= 0.8:
                st.warning("Bạn đã sử dụng từ 80% ngân sách trở lên.")
            else:
                st.success("Chi tiêu đang trong giới hạn.")

            st.divider()


# =====================================================
# 10. BẢY CÔNG CỤ TÀI CHÍNH
# =====================================================

elif menu == "🧮 Công cụ tài chính":

    st.markdown('<div class="main-title">Công cụ tài chính</div>',
                unsafe_allow_html=True)

    st.write(
        "Các công cụ hỗ trợ lập kế hoạch, tính toán "
        "và quản lý tài chính cá nhân."
    )

    tool = st.selectbox(
        "Chọn công cụ",
        [
            "1. Freelancer Rate",
            "2. Thuế thu nhập cá nhân",
            "3. Chia dòng tiền",
            "4. Báo giá / Invoice",
            "5. Fair Split",
            "6. Ngân sách đám cưới / Sinh con",
            "7. Tích lũy mục tiêu"
        ]
    )

    st.divider()

    # -------------------------------------------------
    # CÔNG CỤ 1: FREELANCER RATE
    # -------------------------------------------------

    if tool == "1. Freelancer Rate":

        st.subheader("💻 Tính giá dịch vụ Freelancer")

        st.write(
            "Xác định mức giá cần thu để đạt thu nhập mong muốn."
        )

        income_target = st.number_input(
            "Thu nhập mong muốn mỗi tháng (VNĐ)",
            min_value=0,
            value=15000000,
            step=500000
        )

        working_hours = st.number_input(
            "Số giờ làm việc mỗi tháng",
            min_value=1,
            value=120
        )

        cost = st.number_input(
            "Chi phí hoạt động mỗi tháng (VNĐ)",
            min_value=0,
            value=2000000,
            step=100000
        )

        tax_rate = st.slider(
            "Tỷ lệ dự phòng thuế và phí (%)",
            0, 40, 10
        )

        if st.button("Tính giá Freelancer", key="freelancer"):
            required = (income_target + cost) / (
                1 - tax_rate / 100
            )

            hourly_rate = required / working_hours

            st.success("Kết quả tính toán")

            c1, c2 = st.columns(2)

            c1.metric("Giá mỗi giờ", vnd(hourly_rate))
            c2.metric("Doanh thu mục tiêu", vnd(required))

        st.caption(
            "Đây là mô hình định giá tham khảo, không phải "
            "công thức tính thuế thực tế."
        )

    # -------------------------------------------------
    # CÔNG CỤ 2: THUẾ TNCN
    # -------------------------------------------------

    elif tool == "2. Thuế thu nhập cá nhân":

        st.subheader("🧾 Ước tính thuế thu nhập cá nhân")

        st.warning(
            "Công cụ sử dụng biểu thuế lũy tiến từng phần "
            "đối với thu nhập từ tiền lương, tiền công của "
            "cá nhân cư trú theo quy định áp dụng từ năm 2026. "
            "Các trường hợp đặc biệt cần kiểm tra riêng."
        )

        salary = st.number_input(
            "Tổng thu nhập tháng (VNĐ)",
            min_value=0,
            value=20000000,
            step=500000
        )

        insurance = st.number_input(
            "Các khoản bảo hiểm bắt buộc (VNĐ)",
            min_value=0,
            value=0,
            step=100000
        )

        dependents = st.number_input(
            "Số người phụ thuộc",
            min_value=0,
            max_value=20,
            value=0
        )

        if st.button("Tính thuế TNCN", key="tax"):

            personal_deduction = 15500000
            dependent_deduction = 6200000 * dependents

            taxable = max(
                0,
                salary - insurance -
                personal_deduction -
                dependent_deduction
            )

            brackets = [
                (10_000_000, 0.05),
                (30_000_000, 0.10),
                (60_000_000, 0.20),
                (100_000_000, 0.30),
                (float("inf"), 0.35)
            ]

            tax = 0
            previous = 0

            for limit, rate in brackets:
                portion = min(
                    max(taxable - previous, 0),
                    limit - previous
                )
                tax += portion * rate

                if taxable <= limit:
                    break

                previous = limit

            net_income = salary - insurance - tax

            st.metric("Thu nhập tính thuế", vnd(taxable))
            st.metric("Thuế TNCN ước tính", vnd(tax))
            st.metric("Thu nhập sau thuế", vnd(net_income))

    # -------------------------------------------------
    # CÔNG CỤ 3: CHIA DÒNG TIỀN
    # -------------------------------------------------

    elif tool == "3. Chia dòng tiền":

        st.subheader("💰 Phân bổ dòng tiền cá nhân")

        income = st.number_input(
            "Tổng thu nhập hàng tháng (VNĐ)",
            min_value=0,
            value=int(st.session_state.profile["income"] or 15000000),
            step=500000
        )

        st.write("Thiết lập tỷ lệ phân bổ:")

        essential = st.slider(
            "Nhu cầu thiết yếu (%)",
            0, 100, 50
        )

        savings = st.slider(
            "Tiết kiệm và đầu tư (%)",
            0, 100, 30
        )

        enjoyment = st.slider(
            "Mong muốn cá nhân (%)",
            0, 100, 20
        )

        total = essential + savings + enjoyment

        st.metric("Tổng tỷ lệ phân bổ", f"{total}%")

        if total == 100:
            st.success("Tỷ lệ phân bổ hợp lệ.")

            st.write("### Kết quả phân bổ")

            data = pd.DataFrame({
                "Khoản mục": [
                    "Thiết yếu",
                    "Tiết kiệm và đầu tư",
                    "Mong muốn"
                ],
                "Tỷ lệ (%)": [
                    essential, savings, enjoyment
                ],
                "Số tiền": [
                    income * essential / 100,
                    income * savings / 100,
                    income * enjoyment / 100
                ]
            })

            st.dataframe(data, use_container_width=True, hide_index=True)
            st.bar_chart(data.set_index("Khoản mục")["Số tiền"])

        else:
            st.warning("Tổng tỷ lệ phải bằng 100% mới có kết quả.")

    # -------------------------------------------------
    # CÔNG CỤ 4: BÁO GIÁ / INVOICE
    # -------------------------------------------------

    elif tool == "4. Báo giá / Invoice":

        st.subheader("📄 Tạo báo giá dịch vụ")

        customer = st.text_input("Tên khách hàng")

        service = st.text_input("Tên dịch vụ / sản phẩm")

        quantity = st.number_input(
            "Số lượng",
            min_value=1,
            value=1
        )

        price = st.number_input(
            "Đơn giá (VNĐ)",
            min_value=0,
            value=1000000,
            step=100000
        )

        discount = st.number_input(
            "Giảm giá (%)",
            min_value=0,
            max_value=100,
            value=0
        )

        vat = st.number_input(
            "Thuế VAT (%)",
            min_value=0,
            max_value=100,
            value=0
        )

        subtotal = quantity * price
        discount_amount = subtotal * discount / 100
        after_discount = subtotal - discount_amount
        vat_amount = after_discount * vat / 100
        total = after_discount + vat_amount

        st.divider()

        st.markdown("### BẢNG BÁO GIÁ")

        st.write(f"**Khách hàng:** {customer or 'Chưa nhập'}")
        st.write(f"**Dịch vụ:** {service or 'Chưa nhập'}")

        st.write(f"Giá trị ban đầu: {vnd(subtotal)}")
        st.write(f"Giảm giá: {vnd(discount_amount)}")
        st.write(f"VAT: {vnd(vat_amount)}")

        st.success(f"TỔNG THANH TOÁN: {vnd(total)}")

        invoice_csv = pd.DataFrame([{
            "Khách hàng": customer,
            "Dịch vụ": service,
            "Số lượng": quantity,
            "Đơn giá": price,
            "Giảm giá": discount_amount,
            "VAT": vat_amount,
            "Tổng thanh toán": total
        }])

        download_csv(invoice_csv, "FINORA_invoice.csv")

    # -------------------------------------------------
    # CÔNG CỤ 5: FAIR SPLIT
    # -------------------------------------------------

    elif tool == "5. Fair Split":

        st.subheader("🍽️ Chia hóa đơn công bằng")

        bill = st.number_input(
            "Tổng hóa đơn (VNĐ)",
            min_value=0,
            value=1000000,
            step=50000
        )

        people = st.number_input(
            "Số người tham gia",
            min_value=1,
            max_value=100,
            value=4
        )

        method = st.radio(
            "Phương thức chia",
            ["Chia đều", "Theo tỷ lệ đóng góp"]
        )

        if method == "Chia đều":

            if st.button("Tính tiền mỗi người", key="fair"):
                each = bill / people

                st.success(
                    f"Mỗi người cần trả: **{vnd(each)}**"
                )

        else:

            ratios = []

            st.write("Nhập tỷ lệ đóng góp của từng người:")

            for i in range(int(people)):
                ratio = st.number_input(
                    f"Tỷ lệ người {i+1} (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=100.0 / people,
                    key=f"ratio_{i}"
                )
                ratios.append(ratio)

            if st.button("Tính phân chia", key="ratio_split"):

                if sum(ratios) == 100:
                    result = pd.DataFrame({
                        "Người": [
                            f"Người {i+1}" for i in range(int(people))
                        ],
                        "Tỷ lệ (%)": ratios,
                        "Số tiền": [
                            bill * x / 100 for x in ratios
                        ]
                    })

                    st.dataframe(
                        result,
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.error("Tổng tỷ lệ phải bằng 100%.")

    # -------------------------------------------------
    # CÔNG CỤ 6: NGÂN SÁCH ĐÁM CƯỚI / SINH CON
    # -------------------------------------------------

    elif tool == "6. Ngân sách đám cưới / Sinh con":

        st.subheader("👶 Lập kế hoạch cho sự kiện lớn")

        event = st.selectbox(
            "Chọn kế hoạch",
            ["Đám cưới", "Sinh con"]
        )

        st.write("Nhập các khoản chi phí dự kiến:")

        if event == "Đám cưới":

            items = [
                "Địa điểm tổ chức",
                "Tiệc cưới",
                "Trang phục",
                "Chụp ảnh",
                "Trang trí",
                "Khác"
            ]

        else:

            items = [
                "Khám thai",
                "Sinh con",
                "Đồ dùng cho bé",
                "Sữa và tã",
                "Chăm sóc y tế",
                "Khác"
            ]

        costs = {}

        for item in items:
            costs[item] = st.number_input(
                f"{item} (VNĐ)",
                min_value=0,
                value=0,
                step=500000,
                key=f"event_{event}_{item}"
            )

        total_cost = sum(costs.values())

        st.divider()

        st.metric("TỔNG NGÂN SÁCH", vnd(total_cost))

        current_savings = st.number_input(
            "Số tiền hiện có (VNĐ)",
            min_value=0,
            value=int(st.session_state.profile["savings"]),
            step=500000,
            key="event_savings"
        )

        remaining = max(total_cost - current_savings, 0)

        st.metric("SỐ TIỀN CẦN CHUẨN BỊ", vnd(remaining))

        months = st.number_input(
            "Thời gian chuẩn bị (tháng)",
            min_value=1,
            value=12
        )

        monthly = remaining / months

        st.success(
            f"Mỗi tháng cần tiết kiệm: **{vnd(monthly)}**"
        )

        result = pd.DataFrame({
            "Hạng mục": list(costs.keys()),
            "Chi phí": list(costs.values())
        })

        download_csv(result, "FINORA_event_budget.csv")

    # -------------------------------------------------
    # CÔNG CỤ 7: TÍCH LŨY MỤC TIÊU
    # -------------------------------------------------

    elif tool == "7. Tích lũy mục tiêu":

        st.subheader("🎯 Kế hoạch tích lũy tài chính")

        goal = st.number_input(
            "Số tiền mục tiêu (VNĐ)",
            min_value=0,
            value=int(st.session_state.profile["goal"] or 100000000),
            step=1000000
        )

        current = st.number_input(
            "Số tiền hiện có (VNĐ)",
            min_value=0,
            value=int(st.session_state.profile["savings"]),
            step=500000,
            key="goal_current"
        )

        monthly = st.number_input(
            "Số tiền tiết kiệm mỗi tháng (VNĐ)",
            min_value=0,
            value=3000000,
            step=100000
        )

        interest = st.number_input(
            "Lãi suất năm dự kiến (%)",
            min_value=0.0,
            max_value=30.0,
            value=4.0,
            step=0.5
        )

        if st.button("Tính kế hoạch tích lũy", key="goal"):

            remaining = max(goal - current, 0)

            if remaining == 0:
                st.success("Bạn đã đạt mục tiêu!")
            elif monthly == 0:
                st.warning("Bạn cần nhập số tiền tiết kiệm hàng tháng.")
            else:
                rate = interest / 100 / 12

                balance = float(current)
                months_needed = 0

                while balance < goal and months_needed < 1200:

                    balance = balance * (1 + rate) + monthly
                    months_needed += 1

                if months_needed >= 1200:
                    st.warning("Mục tiêu cần thời gian tích lũy rất dài.")
                else:
                    years = months_needed // 12
                    months = months_needed % 12

                    st.success(
                        f"Bạn cần khoảng {years} năm "
                        f"{months} tháng để đạt mục tiêu."
                    )

                    st.metric(
                        "Số dư dự kiến khi đạt mục tiêu",
                        vnd(balance)
                    )

                    st.metric(
                        "Thời gian tích lũy",
                        f"{months_needed} tháng"
                    )

                    st.caption(
                        "Giả định lãi suất không đổi, lãi nhập gốc "
                        "hàng tháng và đóng tiền vào cuối mỗi tháng."
                    )


# =====================================================
# 11. LỊCH SỬ GIAO DỊCH
# =====================================================

elif menu == "📁 Lịch sử giao dịch":

    st.markdown('<div class="main-title">Lịch sử giao dịch</div>',
                unsafe_allow_html=True)

    df = get_transactions()

    if not df.empty:

        st.write("### Bộ lọc giao dịch")

        col1, col2 = st.columns(2)

        with col1:
            kind_filter = st.selectbox(
                "Loại giao dịch",
                ["Tất cả", "Thu nhập", "Chi tiêu"]
            )

        with col2:
            categories = ["Tất cả"] + sorted(
                df["Danh mục"].dropna().unique().tolist()
            )

            category_filter = st.selectbox(
                "Danh mục",
                categories
            )

        filtered = df.copy()

        if kind_filter != "Tất cả":
            filtered = filtered[
                filtered["Loại"] == kind_filter
            ]

        if category_filter != "Tất cả":
            filtered = filtered[
                filtered["Danh mục"] == category_filter
            ]

        st.dataframe(
            filtered.sort_values("Ngày", ascending=False),
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        income_total = filtered.loc[
            filtered["Loại"] == "Thu nhập", "Số tiền"
        ].sum()

        expense_total = filtered.loc[
            filtered["Loại"] == "Chi tiêu", "Số tiền"
        ].sum()

        c1, c2, c3 = st.columns(3)

        c1.metric("Tổng thu nhập", vnd(income_total))
        c2.metric("Tổng chi tiêu", vnd(expense_total))
        c3.metric("Chênh lệch", vnd(income_total-expense_total))

        download_csv(filtered, "FINORA_history.csv")

    else:
        st.info("Chưa có dữ liệu giao dịch.")

# =====================================================
# 12. FOOTER
# =====================================================

st.sidebar.divider()

st.sidebar.markdown("""
<div style="text-align:center;">
    <p style="color:#55D6A5;font-size:13px;font-weight:700;">
        FINORA
    </p>
    <p style="font-size:11px;color:#AAB8C8;">
        Smart Money - Better Life
    </p>
    <p style="font-size:10px;color:#718096;">
        Personal Finance Management System
    </p>
</div>
""", unsafe_allow_html=True)
