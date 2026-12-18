
# ============================================================
# 1. IMPORT THƯ VIỆN
# ============================================================

import streamlit as st
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

from datetime import date


# ============================================================
# 2. CẤU HÌNH WEBSITE
# ============================================================

st.set_page_config(
    page_title="Biểu đồ giá cổ phiếu",
    page_icon="📈",
    layout="wide"
)

st.title("📈 BIỂU ĐỒ GIÁ ĐÓNG CỬA CỦA 3 CỔ PHIẾU VIỆT NAM")

st.write(
    "Nhập mã 3 cổ phiếu và chọn ngày bắt đầu "
    "để xem biểu đồ giá đóng cửa."
)

st.info(
    "Ví dụ: HPG.VN, FPT.VN, VCB.VN. "
    "Nếu chỉ nhập HPG, ứng dụng sẽ tự thêm .VN."
)


# ============================================================
# 3. HÀM CHUẨN HÓA MÃ CỔ PHIẾU
# ============================================================

def normalize_stock(stock):

    stock = stock.strip().upper()

    if not stock:
        return ""

    if "." not in stock and not stock.startswith("^"):
        stock = stock + ".VN"

    return stock


# ============================================================
# 4. HÀM TẢI DỮ LIỆU CỔ PHIẾU
# ============================================================

def get_stock_data(stock, start_date):

    try:

        ticker = yf.Ticker(stock)

        data = ticker.history(
            start=start_date,
            auto_adjust=False
        )

        # Kiểm tra dữ liệu có trống không
        if data is None or data.empty:

            return None

        # Kiểm tra có cột Close không
        if "Close" not in data.columns:

            return None

        # Lấy giá đóng cửa
        close = data["Close"]

        # Chuyển dữ liệu thành số
        close = pd.to_numeric(
            close,
            errors="coerce"
        )

        # Loại bỏ dữ liệu trống
        close = close.dropna()

        # Kiểm tra sau khi loại bỏ dữ liệu trống
        if close.empty:

            return None

        return close

    except Exception as e:

        st.warning(
            f"Không thể tải dữ liệu {stock}: {e}"
        )

        return None


# ============================================================
# 5. Ô NHẬP MÃ CỔ PHIẾU
# ============================================================

col1, col2, col3 = st.columns(3)

with col1:

    stock1 = st.text_input(
        "Nhập mã cổ phiếu thứ 1",
        "HPG.VN"
    )

with col2:

    stock2 = st.text_input(
        "Nhập mã cổ phiếu thứ 2",
        "FPT.VN"
    )

with col3:

    stock3 = st.text_input(
        "Nhập mã cổ phiếu thứ 3",
        "VCB.VN"
    )


# ============================================================
# 6. CHỌN NGÀY BẮT ĐẦU
# ============================================================

start_date = st.date_input(
    "Chọn ngày bắt đầu",
    value=date(2008, 1, 1),
    max_value=date.today()
)


# ============================================================
# 7. NÚT VẼ BIỂU ĐỒ
# ============================================================

if st.button(
    "📊 VẼ BIỂU ĐỒ",
    type="primary",
    use_container_width=True
):

    # Chuẩn hóa mã cổ phiếu
    stocks = [
        normalize_stock(stock1),
        normalize_stock(stock2),
        normalize_stock(stock3)
    ]

    # Loại bỏ ô nhập trống
    stocks = [
        stock for stock in stocks
        if stock
    ]

    # Kiểm tra dữ liệu đầu vào
    if not stocks:

        st.error("Vui lòng nhập ít nhất một mã cổ phiếu.")

        st.stop()

    # Kiểm tra mã trùng lặp
    if len(stocks) != len(set(stocks)):

        st.error("Bạn đã nhập mã cổ phiếu trùng nhau.")

        st.stop()

    # Kiểm tra ngày bắt đầu
    if start_date > date.today():

        st.error("Ngày bắt đầu không được lớn hơn ngày hiện tại.")

        st.stop()

    # ========================================================
    # 8. TẢI DỮ LIỆU TỪ YAHOO FINANCE
    # ========================================================

    close_prices = {}

    progress = st.progress(0)

    status = st.empty()

    for i, stock in enumerate(stocks):

        status.write(
            f"Đang tải dữ liệu: {stock}..."
        )

        data = get_stock_data(
            stock,
            start_date
        )

        if data is not None:

            close_prices[stock] = data

        progress.progress(
            (i + 1) / len(stocks)
        )

    status.empty()

    progress.empty()

    # ========================================================
    # 9. KIỂM TRA DỮ LIỆU SAU KHI TẢI
    # ========================================================

    if not close_prices:

        st.error(
            "Không tải được dữ liệu của bất kỳ mã cổ phiếu nào. "
            "Hãy kiểm tra mã chứng khoán hoặc thử lại."
        )

        st.stop()

    # Thông báo mã không tải được
    failed_stocks = [
        stock for stock in stocks
        if stock not in close_prices
    ]

    if failed_stocks:

        st.warning(
            "Không có dữ liệu cho: "
            + ", ".join(failed_stocks)
        )

    # ========================================================
    # 10. GỘP DỮ LIỆU GIÁ ĐÓNG CỬA
    # ========================================================

    close_df = pd.concat(
        close_prices,
        axis=1
    )

    close_df.columns.name = "Mã cổ phiếu"

    # ========================================================
    # 11. VẼ BIỂU ĐỒ
    # ========================================================

    st.subheader(
        "Biểu đồ giá đóng cửa các cổ phiếu"
    )

    fig, ax = plt.subplots(
        figsize=(14, 7)
    )

    for stock in close_df.columns:

        series = close_df[stock].dropna()

        if not series.empty:

            ax.plot(
                series.index,
                series.values,
                label=stock,
                linewidth=1.5
            )

    ax.set_title(
        "BIỂU ĐỒ GIÁ ĐÓNG CỬA CỔ PHIẾU",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Ngày giao dịch",
        fontsize=11
    )

    ax.set_ylabel(
        "Giá đóng cửa (VND)",
        fontsize=11
    )

    ax.legend()

    ax.grid(
        True,
        linestyle="--",
        alpha=0.5
    )

    fig.autofmt_xdate()

    plt.tight_layout()

    st.pyplot(
        fig,
        use_container_width=True
    )

    plt.close(fig)

    # ========================================================
    # 12. GIÁ ĐÓNG CỬA MỚI NHẤT
    # ========================================================

    st.subheader(
        "💰 GIÁ ĐÓNG CỬA CỦA NGÀY GIAO DỊCH GẦN NHẤT"
    )

    latest_data = []

    for stock in close_df.columns:

        # Lấy dữ liệu hợp lệ
        series = close_df[stock].dropna()

        # KIỂM TRA TRƯỚC KHI SỬ DỤNG ILOC[-1]
        if not series.empty:

            latest_price = series.iloc[-1]

            latest_date = series.index[-1]

            latest_data.append({

                "Mã cổ phiếu": stock,

                "Ngày giao dịch": str(
                    latest_date.date()
                ),

                "Giá đóng cửa (VND)": round(
                    float(latest_price), 2
                )

            })

        else:

            st.warning(
                f"{stock}: Không có giá đóng cửa hợp lệ."
            )

    # Hiển thị bảng giá
    if latest_data:

        latest_df = pd.DataFrame(
            latest_data
        )

        st.dataframe(
            latest_df,
            use_container_width=True,
            hide_index=True
        )

    # ========================================================
    # 13. HIỂN THỊ DỮ LIỆU LỊCH SỬ
    # ========================================================

    st.subheader(
        "📋 BẢNG DỮ LIỆU GIÁ ĐÓNG CỬA LỊCH SỬ"
    )

    st.dataframe(
        close_df,
        use_container_width=True
    )

    # ========================================================
    # 14. TẢI FILE EXCEL
    # ========================================================

    excel_data = close_df.to_excel(
        None,
        engine="openpyxl"
    )

    st.download_button(
        label="📥 Tải dữ liệu giá cổ phiếu Excel",
        data=excel_data,
        file_name="gia_dong_cua_co_phieu.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    st.success(
        "Đã hoàn thành tải dữ liệu và vẽ biểu đồ!"
    )
