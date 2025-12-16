from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from app.models import Sales, Cars, db
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA

owner_bp = Blueprint('owner', __name__, url_prefix='/owner')

@owner_bp.route('/forecast', methods=['GET'])
@login_required
def forecast():
    if current_user.role != 'owner':
        return "Hanya owner yang bisa mengakses halaman ini", 403

    # Ambil semua data penjualan join Cars
    rows = db.session.query(Sales, Cars).join(Cars, Sales.car_id == Cars.id).all()
    if not rows:
        return render_template('owner/forecast.html', forecast_data=None, sales_data=None, chart_data=None, filter_month=None)

    # BUILD full dataframe (semua data) -> dipakai untuk chart (agar sumbu waktu lengkap)
    df_all = pd.DataFrame([{
        'car_id': r.Sales.car_id,
        'model': r.Cars.model,
        'tanggal': pd.to_datetime(r.Sales.tanggal),
        'jumlah_terjual': r.Sales.jumlah_terjual
    } for r in rows]).sort_values('tanggal')

    # copy for filtering/forecasting (data akan dipotong bila owner memilih bulan)
    data = df_all.copy()

    # Filter berdasarkan bulan (optional)
    filter_month = request.args.get('month')  # format 'YYYY-MM'
    if filter_month:
        try:
            y, m = map(int, filter_month.split('-'))
            data = data[(data['tanggal'].dt.year == y) & (data['tanggal'].dt.month == m)]
        except:
            filter_month = None

    # --- Forecast per model (gunakan `data` yang sudah difilter) ---
    forecast_results = []
    for model_name, group in data.groupby('model'):
        ts = group.set_index('tanggal').resample('M').sum()['jumlah_terjual'].asfreq('M').fillna(0)
        if len(ts) < 3:
            forecast = int(ts.iloc[-1]) if len(ts) > 0 else 0
        else:
            try:
                model_arima = ARIMA(ts, order=(1,1,0))
                model_fit = model_arima.fit()
                forecast = float(model_fit.forecast(steps=1)[0])
            except Exception:
                forecast = float(ts.iloc[-1])
        forecast_results.append({'model': model_name, 'forecast': round(forecast)})

    # Tabel penjualan (pakai `data` yang mungkin sudah difilter)
    sales_data = data.to_dict(orient='records')

    # --- CHART DATA: gunakan df_all agar sumbu X mencakup seluruh periode ---
    # buat rentang bulan dari df_all
    min_date = df_all['tanggal'].min().to_period('M').to_timestamp()
    max_date = df_all['tanggal'].max().to_period('M').to_timestamp()
    all_months = pd.date_range(start=min_date, end=max_date, freq='M')

    chart_data = {'labels': [d.strftime('%Y-%m') for d in all_months], 'datasets': []}
    colors = [
        'rgb(75, 192, 192)', 'rgb(255, 99, 132)', 'rgb(54, 162, 235)',
        'rgb(255, 206, 86)', 'rgb(153,102,255)', 'rgb(255,159,64)',
        'rgb(99,255,132)', 'rgb(255,99,199)', 'rgb(140,140,255)'
    ]

    for i, (model_name, group) in enumerate(df_all.groupby('model')):
        # total terjual per bulan untuk model ini (pada rentang all_months)
        ts_model = group.set_index('tanggal').resample('M').sum()['jumlah_terjual'].asfreq('M').fillna(0)
        ts_model = ts_model.reindex(all_months, fill_value=0)
        chart_data['datasets'].append({
            'label': model_name,
            'data': [int(x) for x in ts_model.tolist()],
            'borderColor': colors[i % len(colors)],
            'fill': False
        })

    return render_template(
        'owner/forecast.html',
        forecast_data=forecast_results,
        sales_data=sales_data,
        chart_data=chart_data,
        filter_month=filter_month
    )
