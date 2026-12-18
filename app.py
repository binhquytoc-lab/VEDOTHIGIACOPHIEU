
# ============================================================
# APP: BIỂU ĐỒ GIÁ ĐÓNG CỬA 3 CỔ PHIẾU VIỆT NAM
# ============================================================

# 1. IMPORT THƯ VIỆN
import streamlit as st
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

from datetime import date
from io import BytesIO


# ============================================================
# 2. CẤU HÌNH WEBSITE
# ============================================================

st.set_page_config(
    page_title="Biểu đồ giá cổ phiếu",
    page_icon="📈",
    layout="wide"
)

st.title("📈 BIỂU ĐỒ GIÁ ĐÓNG CỬA CỔ PHIẾU VIỆT NAM")

st.write(
    "Ứng dụng theo dõi và so sánh giá đóng cửa "
    "của tối đa 3 cổ phiếu Việt Nam."
)

st.info(
    "Nhập mã cổ phiếu như HPG, FPT, VCB "
    "hoặc HPG.VN, FPT.VN, VCB.VN."
)


# ============================================================
# 3. CHUẨN HÓA MÃ CỔ PHIẾU
# ============================================================

def normalize_stock(stock):

    stock = stock.strip().upper()

    if not stock:
        return ""

    if "." not in stock and not stock.startswith("^"):
        stock = stock + ".VN"

    return stock


# ============================================================
# 4. HÀM TẢI DỮ LIỆU YAHOO FINANCE
# ============================================================

@st.cache_data(ttl=600, show_spinner=False)
def get_stock_data(stock, start_date):

    try:

        ticker = yf.Ticker(stock)

        data = ticker.history(
            start=start_date,
            auto_adjust=False,
            actions=False
        )

        if data is None or data.empty:
            return None

        if "Close" not in data.columns:
            return None

        close = pd.to_numeric(
            data["Close"],
            errors="coerce"
        )

        close = close.dropna()

        if close.empty:
            return None

        return close

    except Exception:
        return None


# ============================================================
# 5. HÀM TẠO FILE EXCEL TRONG BỘ NHỚ
# ============================================================

def create_excel(dataframe):

    # Tạo bộ nhớ tạm để lưu file Excel
    output = BytesIO()

    # Sao chép dữ liệu, không thay đổi dữ liệu gốc
    export_df = dataframe.copy()

    # XỬ LÝ LỖI TIMEZONE
    # Excel không hỗ trợ datetime có timezone

    if isinstance(export_df.index, pd.DatetimeIndex):

        if export_df.index.tz is not None:

            export_df.index = (
                export_df.index.tz_localize(None)
            )

    # Đặt tên cột ngày giao dịch
    export_df.index.name = "Ngày giao dịch"

    # Xuất Excel vào bộ nhớ
    with pd.ExcelWriter(
        output,
        engine="openpyxl",
        datetime_format="yyyy-mm-dd"
    ) as writer:

        export_df.to_excel(
            writer,
            sheet_name="Gia_dong_cua"
        )

        # Điều chỉnh độ rộng cột
        worksheet = writer.sheets["Gia_dong_cua"]

        worksheet.column_dimensions["A"].width = 20

        for column in range(2, len(export_df.columns) + 2):

            from openpyxl.utils import get_column_letter

            letter = get_column_letter(column)

            worksheet.column_dimensions[letter].width = 18

    # Đưa con trỏ về đầu file
    output.seek(0)

    return output.getvalue()


# ============================================================
# 6. GIAO DIỆN NHẬP MÃ CỔ PHIẾU
# ============================================================

st.subheader("1. Nhập mã cổ phiếu")

col1, col2, col3 = st.columns(3)

with col1:

    stock1 = st.text_input(
        "Mã cổ phiếu thứ nhất",
        value="HPG"
    )

with col2:

    stock2 = st.text_input(
        "Mã cổ phiếu thứ hai",
        value="FPT"
    )

with col3:

    stock3 = st.text_input(
        "Mã cổ phiếu thứ ba",
        value="VCB"
    )


# ============================================================
# 7. CHỌN NGÀY BẮT ĐẦU
# ============================================================

st.subheader("2. Chọn thời gian")

start_date = st.date_input(
    "Ngày bắt đầu",
    value=date(2008, 1, 1),
    max_value=date.today()
)


# ============================================================
# 8. NÚT VẼ BIỂU ĐỒ
# ============================================================

if st.button(
    "📊 VẼ BIỂU ĐỒ",
    type="primary",
    use_container_width=True
):

    # --------------------------------------------------------
    # 8.1. KIỂM TRA ĐẦU VÀO
    # --------------------------------------------------------

    stocks = [
        normalize_stock(stock1),
        normalize_stock(stock2),
        normalize_stock(stock3)
    ]

    stocks = [
        stock for stock in stocks
        if stock
    ]

    if not stocks:

        st.error("Vui lòng nhập ít nhất một mã cổ phiếu.")

        st.stop()

    if len(stocks) != len(set(stocks)):

        st.error("Bạn đã nhập mã cổ phiếu bị trùng.")

        st.stop()

    # --------------------------------------------------------
    # 8.2. TẢI DỮ LIỆU
    # --------------------------------------------------------

    st.subheader("3. Đang tải dữ liệu cổ phiếu")

    close_prices = {}

    progress = st.progress(0)

    status_text = st.empty()

    for i, stock in enumerate(stocks):

        status_text.write(
            f"Đang tải dữ liệu {stock}..."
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

    progress.empty()

    status_text.empty()

    # --------------------------------------------------------
    # 8.3. KIỂM TRA DỮ LIỆU
    # --------------------------------------------------------

    if not close_prices:

        st.error(
            "Không tải được dữ liệu cổ phiếu. "
            "Vui lòng kiểm tra mã cổ phiếu, ngày bắt đầu "
            "hoặc thử lại sau."
        )

        st.stop()

    failed_stocks = [
        stock for stock in stocks
        if stock not in close_prices
    ]

    if failed_stocks:

        st.warning(
            "Không tải được dữ liệu: "
            + ", ".join(failed_stocks)
        )

    st.success(
        f"Đã tải thành công {len(close_prices)} mã cổ phiếu."
    )

    # --------------------------------------------------------
    # 8.4. GỘP DỮ LIỆU
    # --------------------------------------------------------

    close_df = pd.concat(
        close_prices,
        axis=1
    )

    close_df.columns.name = "Mã cổ phiếu"

    close_df.index.name = "Ngày giao dịch"

    # Sắp xếp ngày giao dịch
    close_df = close_df.sort_index()

    # --------------------------------------------------------
    # 8.5. VẼ BIỂU ĐỒ
    # --------------------------------------------------------

    st.subheader("4. BIỂU ĐỒ GIÁ ĐÓNG CỬA")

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
                linewidth=1.6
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

    # --------------------------------------------------------
    # 8.6. GIÁ ĐÓNG CỬA MỚI NHẤT
    # --------------------------------------------------------

    st.subheader(
        "5. GIÁ ĐÓNG CỬA NGÀY GIAO DỊCH GẦN NHẤT"
    )

    latest_data = []

    cols = st.columns(len(close_df.columns))

    for i, stock in enumerate(close_df.columns):

        series = close_df[stock].dropna()

        # Kiểm tra dữ liệu trước khi lấy phần tử cuối
        if series.empty:
            continue

        latest_price = float(series.iloc[-1])

        latest_date = series.index[-1]

        latest_data.append({

            "Mã cổ phiếu": stock,

            "Ngày giao dịch": str(latest_date.date()),

            "Giá đóng cửa (VND)": round(
                latest_price, 2
            )

        })

        with cols[i]:

            st.metric(
                label=stock,
                value=f"{latest_price:,.0f} VND"
            )

            st.caption(
                f"Ngày: {latest_date.date()}"
            )

    # --------------------------------------------------------
    # 8.7. BẢNG GIÁ MỚI NHẤT
    # --------------------------------------------------------

    if latest_data:

        latest_df = pd.DataFrame(
            latest_data
        )

        st.dataframe(
            latest_df,
            use_container_width=True,
            hide_index=True
        )

    # --------------------------------------------------------
    # 8.8. BẢNG DỮ LIỆU LỊCH SỬ
    # --------------------------------------------------------

    st.subheader(
        "6. BẢNG DỮ LIỆU GIÁ ĐÓNG CỬA LỊCH SỬ"
    )

    st.dataframe(
        close_df,
        use_container_width=True
    )

    # --------------------------------------------------------
    # 8.9. XUẤT FILE EXCEL
    # --------------------------------------------------------

    st.subheader(
        "7. TẢI DỮ LIỆU VỀ MÁY"
    )

    try:

        excel_data = create_excel(
            close_df
        )

        st.download_button(
            label="📥 TẢI FILE EXCEL",
            data=excel_data,
            file_name="gia_dong_cua_co_phieu.xlsx",
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            use_container_width=True
        )

    except Exception as e:

        st.error(
            f"Không thể tạo file Excel: {str(e)}"
        )

    st.success(
        "Đã hoàn thành xử lý dữ liệu!"
    )
