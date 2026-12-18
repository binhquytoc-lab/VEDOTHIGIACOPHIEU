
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
import time


# ============================================================
# 2. CẤU HÌNH WEBSITE
# ============================================================

st.set_page_config(
    page_title="Biểu đồ giá cổ phiếu Việt Nam",
    page_icon="📈",
    layout="wide"
)

st.title("📈 BIỂU ĐỒ GIÁ ĐÓNG CỬA 3 CỔ PHIẾU VIỆT NAM")

st.write(
    "Theo dõi, so sánh giá đóng cửa và tải dữ liệu "
    "lịch sử của 3 cổ phiếu trên thị trường Việt Nam."
)

st.info(
    "Nhập mã cổ phiếu: HPG, FPT, VCB "
    "hoặc HPG.VN, FPT.VN, VCB.VN."
)


# ============================================================
# 3. CHUẨN HÓA MÃ CỔ PHIẾU
# ============================================================

def normalize_stock(stock):

    stock = str(stock).strip().upper()

    if not stock:
        return ""

    if "." not in stock and not stock.startswith("^"):
        stock = stock + ".VN"

    return stock


# ============================================================
# 4. HÀM LẤY CỘT CLOSE TỪ YAHOO FINANCE
# ============================================================

def extract_close(data, stock):

    if data is None or data.empty:
        return None

    # Trường hợp dữ liệu có MultiIndex
    if isinstance(data.columns, pd.MultiIndex):

        close_column = None

        for column in data.columns:

            if "Close" in column:

                close_column = column
                break

        if close_column is None:
            return None

        close = data[close_column]

    else:

        if "Close" not in data.columns:
            return None

        close = data["Close"]

    # Nếu kết quả vẫn là DataFrame thì lấy cột đầu tiên
    if isinstance(close, pd.DataFrame):

        if close.shape[1] == 0:
            return None

        close = close.iloc[:, 0]

    # Chuyển thành Series
    close = pd.Series(close)

    # Chuyển dữ liệu thành số
    close = pd.to_numeric(
        close,
        errors="coerce"
    )

    # Loại bỏ dữ liệu trống
    close = close.dropna()

    # Loại bỏ giá không hợp lệ
    close = close[close > 0]

    if close.empty:
        return None

    close.name = stock

    return close


# ============================================================
# 5. PHƯƠNG THỨC TẢI DỮ LIỆU THỨ NHẤT
# SỬ DỤNG YF.DOWNLOAD
# ============================================================

def download_method_1(stock, start_date):

    data = yf.download(
        tickers=stock,
        start=start_date,
        auto_adjust=False,
        progress=False,
        threads=False,
        group_by="column"
    )

    return extract_close(data, stock)


# ============================================================
# 6. PHƯƠNG THỨC TẢI DỮ LIỆU THỨ HAI
# SỬ DỤNG YF.TICKER().HISTORY()
# ============================================================

def download_method_2(stock, start_date):

    ticker = yf.Ticker(stock)

    data = ticker.history(
        start=start_date,
        auto_adjust=False,
        actions=False
    )

    return extract_close(data, stock)


# ============================================================
# 7. HÀM TẢI DỮ LIỆU CÓ THỬ LẠI
# ============================================================

def get_stock_data(stock, start_date):

    errors = []

    # Thử tải tối đa 3 lần
    for attempt in range(1, 4):

        try:

            # Phương thức 1
            close = download_method_1(
                stock,
                start_date
            )

            if close is not None and not close.empty:

                return close, None

        except Exception as e:

            errors.append(
                f"Lần {attempt} - download: {str(e)}"
            )

        # Nếu phương thức 1 không có dữ liệu
        # Thử phương thức 2

        try:

            close = download_method_2(
                stock,
                start_date
            )

            if close is not None and not close.empty:

                return close, None

        except Exception as e:

            errors.append(
                f"Lần {attempt} - history: {str(e)}"
            )

        # Nghỉ trước khi thử lại
        if attempt < 3:
            time.sleep(2)

    error_message = (
        "Không nhận được dữ liệu hợp lệ từ Yahoo Finance. "
        + " | ".join(errors[-3:])
    )

    return None, error_message


# ============================================================
# 8. HÀM XỬ LÝ TIMEZONE VÀ XUẤT EXCEL
# ============================================================

def create_excel(dataframe):

    output = BytesIO()

    export_df = dataframe.copy()

    # Loại bỏ timezone khỏi index
    if isinstance(export_df.index, pd.DatetimeIndex):

        if export_df.index.tz is not None:

            export_df.index = (
                export_df.index.tz_localize(None)
            )

    export_df.index.name = "Ngày giao dịch"

    with pd.ExcelWriter(
        output,
        engine="openpyxl",
        datetime_format="yyyy-mm-dd"
    ) as writer:

        export_df.to_excel(
            writer,
            sheet_name="Gia_dong_cua"
        )

        worksheet = writer.sheets["Gia_dong_cua"]

        worksheet.column_dimensions["A"].width = 20

        for col in range(2, len(export_df.columns) + 2):

            from openpyxl.utils import get_column_letter

            letter = get_column_letter(col)

            worksheet.column_dimensions[letter].width = 18

    output.seek(0)

    return output.getvalue()


# ============================================================
# 9. GIAO DIỆN NHẬP MÃ CỔ PHIẾU
# ============================================================

st.subheader("1. NHẬP MÃ CỔ PHIẾU")

col1, col2, col3 = st.columns(3)

with col1:

    stock1 = st.text_input(
        "Mã cổ phiếu thứ nhất",
        value="HPG",
        key="stock1"
    )

with col2:

    stock2 = st.text_input(
        "Mã cổ phiếu thứ hai",
        value="FPT",
        key="stock2"
    )

with col3:

    stock3 = st.text_input(
        "Mã cổ phiếu thứ ba",
        value="VCB",
        key="stock3"
    )


# ============================================================
# 10. CHỌN NGÀY BẮT ĐẦU
# ============================================================

st.subheader("2. CHỌN THỜI GIAN")

start_date = st.date_input(
    "Ngày bắt đầu",
    value=date(2008, 1, 1),
    max_value=date.today()
)


# ============================================================
# 11. NÚT VẼ BIỂU ĐỒ
# ============================================================

if st.button(
    "📊 VẼ BIỂU ĐỒ",
    type="primary",
    use_container_width=True
):

    # --------------------------------------------------------
    # 11.1. KIỂM TRA ĐẦU VÀO
    # --------------------------------------------------------

    stocks = [
        normalize_stock(stock1),
        normalize_stock(stock2),
        normalize_stock(stock3)
    ]

    if any(not stock for stock in stocks):

        st.error(
            "Vui lòng nhập đầy đủ 3 mã cổ phiếu."
        )

        st.stop()

    if len(set(stocks)) != 3:

        st.error(
            "Ba mã cổ phiếu không được trùng nhau."
        )

        st.stop()

    if start_date > date.today():

        st.error("Ngày bắt đầu không hợp lệ.")

        st.stop()

    # --------------------------------------------------------
    # 11.2. TẢI RIÊNG TỪNG MÃ CỔ PHIẾU
    # --------------------------------------------------------

    st.subheader("3. KẾT QUẢ TẢI DỮ LIỆU")

    close_prices = {}

    failed_stocks = {}

    progress = st.progress(0)

    status = st.empty()

    for i, stock in enumerate(stocks):

        status.info(
            f"Đang tải mã cổ phiếu {i + 1}/3: {stock}"
        )

        close, error = get_stock_data(
            stock,
            start_date
        )

        if close is not None and not close.empty:

            close_prices[stock] = close

            st.success(
                f"✓ {stock}: Tải thành công "
                f"{len(close)} phiên giao dịch."
            )

        else:

            failed_stocks[stock] = error

            st.error(
                f"✗ {stock}: Không tải được dữ liệu."
            )

        progress.progress(
            (i + 1) / 3
        )

    progress.empty()

    status.empty()

    # --------------------------------------------------------
    # 11.3. KIỂM TRA KẾT QUẢ
    # --------------------------------------------------------

    if failed_stocks:

        st.warning(
            "Các mã sau chưa tải được dữ liệu: "
            + ", ".join(failed_stocks.keys())
        )

        with st.expander("Xem chi tiết lỗi tải dữ liệu"):

            for stock, error in failed_stocks.items():

                st.write(f"**{stock}**")

                st.code(error or "Không có dữ liệu hợp lệ.")

    if not close_prices:

        st.error(
            "Không có dữ liệu cổ phiếu để vẽ biểu đồ. "
            "Vui lòng kiểm tra kết nối và mã chứng khoán."
        )

        st.stop()

    # --------------------------------------------------------
    # 11.4. GỘP DỮ LIỆU
    # --------------------------------------------------------

    close_df = pd.concat(
        close_prices,
        axis=1
    )

    close_df.columns.name = "Mã cổ phiếu"

    close_df.index.name = "Ngày giao dịch"

    close_df = close_df.sort_index()

    # --------------------------------------------------------
    # 11.5. VẼ BIỂU ĐỒ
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
                linewidth=1.8
            )

    ax.set_title(
        "BIỂU ĐỒ GIÁ ĐÓNG CỬA CỔ PHIẾU",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_xlabel("Ngày giao dịch")

    ax.set_ylabel("Giá đóng cửa (VND)")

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
    # 11.6. GIÁ ĐÓNG CỬA MỚI NHẤT
    # --------------------------------------------------------

    st.subheader(
        "5. GIÁ ĐÓNG CỬA NGÀY GIAO DỊCH GẦN NHẤT"
    )

    latest_data = []

    cols = st.columns(len(close_df.columns))

    for i, stock in enumerate(close_df.columns):

        series = close_df[stock].dropna()

        if series.empty:
            continue

        latest_price = float(series.iloc[-1])

        latest_date = series.index[-1]

        latest_data.append({

            "Mã cổ phiếu": stock,

            "Ngày giao dịch": str(
                latest_date.date()
            ),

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
                f"Ngày giao dịch: {latest_date.date()}"
            )

    if latest_data:

        st.dataframe(
            pd.DataFrame(latest_data),
            use_container_width=True,
            hide_index=True
        )

    # --------------------------------------------------------
    # 11.7. BẢNG DỮ LIỆU LỊCH SỬ
    # --------------------------------------------------------

    st.subheader(
        "6. BẢNG DỮ LIỆU GIÁ ĐÓNG CỬA LỊCH SỬ"
    )

    st.dataframe(
        close_df,
        use_container_width=True
    )

    # --------------------------------------------------------
    # 11.8. XUẤT EXCEL
    # --------------------------------------------------------

    st.subheader("7. TẢI DỮ LIỆU EXCEL")

    try:

        excel_data = create_excel(close_df)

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
            f"Lỗi xuất Excel: {str(e)}"
        )

    st.success(
        f"Hoàn thành! Đã xử lý {len(close_prices)}/3 mã cổ phiếu."
    )
