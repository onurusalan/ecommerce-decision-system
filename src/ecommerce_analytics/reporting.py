from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def write_json(payload: dict[str, Any], path: Path) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def _money(value: float) -> str:
    return f"£{value:,.0f}"


def build_findings_markdown(
    metrics: dict[str, Any],
    monthly: pd.DataFrame,
    countries: pd.DataFrame,
    products: pd.DataFrame,
    customers: pd.DataFrame,
) -> str:
    peak_month = monthly.loc[monthly["net_sales"].idxmax()]
    top_country = countries.iloc[0]
    top_five_product_share = float(products.head(5)["gross_sales"].sum() / metrics["gross_sales"])
    at_risk = customers.loc[customers["segment"].eq("At risk")]
    at_risk_value = float(at_risk["net_sales"].clip(lower=0).sum())
    known_net = float(customers["net_sales"].clip(lower=0).sum())

    return f"""# Analitik Bulgular

## Yönetici özeti

- İncelenen dönem **{metrics['date_min']}–{metrics['date_max']}** ve kaynakta **{metrics['source_rows']:,}** işlem satırı bulunuyor.
- Geçerli satırlardan hesaplanan brüt satış {_money(metrics['gross_sales'])}; iptal tutarı {_money(metrics['cancellation_amount'])}; net satış {_money(metrics['net_sales'])}.
- **{metrics['completed_orders']:,}** tamamlanan siparişte ortalama sipariş değeri {_money(metrics['average_order_value'])}.
- Değer bazlı iptal oranı **{metrics['cancellation_value_rate']:.1%}**; bu metrik kâr veya ürün iade oranı değildir.
- Kimliği bilinen aktif müşterilerin **{metrics['repeat_customer_rate']:.1%}** kadarı en az iki tamamlanan sipariş vermiştir. Brüt satışın **{metrics['known_customer_sales_coverage']:.1%}** kadarı bilinen müşteri kimliğiyle eşleşmektedir.

## Karar açısından önemli gözlemler

1. En yüksek net satış ayı **{peak_month['month']}** ve net satış {_money(float(peak_month['net_sales']))}. Bu dönem kampanya, stok ve operasyon kapasitesi planı için ayrı incelenmelidir.
2. En büyük pazar **{top_country['country']}**; brüt satışın **{float(top_country['sales_share']):.1%}** kadarını oluşturuyor. Bu yoğunlaşma, büyüme kadar coğrafi bağımlılık riski de yaratır.
3. İlk beş stok kodu toplam brüt satışın **{top_five_product_share:.1%}** kadarını oluşturuyor. Kaynakta posta/servis kodları da bulunduğundan her stok kodu fiziksel ürün varsayılmamalı; ticari incelemede gelir ve iptal oranı birlikte izlenmelidir.
4. RFM kuralına göre “At risk” segmentinde {_money(at_risk_value)} pozitif net değer bulunuyor; bu, kimliği bilinen müşteri değerinin **{(at_risk_value / known_net if known_net else 0):.1%}** kadarıdır.
5. Kayıtta maliyet/COGS bulunmadığı için kârlılık hesaplanmamıştır. Net satış, brüt satıştan iptal tutarının çıkarılmasıdır; kâr değildir.

## Yorum sınırı

Bu çalışma betimleyici ve tanısal bir karar desteğidir. Veriden tek başına kampanya etkisi, iptal nedeni veya nedensellik çıkarılamaz. Öneriler kontrollü iş deneyi ve operasyonel doğrulama gerektirir.
"""


def build_recommendations_markdown(
    metrics: dict[str, Any], countries: pd.DataFrame, products: pd.DataFrame, customers: pd.DataFrame
) -> str:
    high_cancel_products = products.loc[products["gross_sales"].gt(0)].nlargest(
        10, "cancellation_amount"
    )
    product_codes = ", ".join(high_cancel_products.head(5)["stock_code"].astype(str))
    top_country = str(countries.iloc[0]["country"])
    at_risk_count = int(customers["segment"].eq("At risk").sum())
    return f"""# Yönetim Önerileri

| Öncelik | Karar / aksiyon | Dayanak | Ölçüm | Koruma kuralı |
|---|---|---|---|---|
| P1 | İptal kök-neden incelemesi başlat | Değer bazlı iptal oranı {metrics['cancellation_value_rate']:.1%}; yüksek iptal tutarlı stok kodları: {product_codes} | İptal tutarı, iptal siparişi, stok-kodu bazlı iptal oranı | Sebep kodu olmadan nedensel iddia kurma |
| P1 | Yüksek sezonda stok ve iş gücü senaryosu oluştur | Aylık satış tepe noktası ve sipariş yoğunluğu | Net satış, tamamlanan sipariş, servis süresi | Kısmi dönemleri yıllık büyüme gibi yorumlama |
| P2 | “At risk” müşteri grubu için kontrollü geri-kazanım testi tasarla | {at_risk_count:,} müşteri kural-temelli risk segmentinde | Yeniden satın alma, artımlı gelir, indirim maliyeti | Kontrol grubu ve iletişim izni olmadan yaygınlaştırma |
| P2 | {top_country} dışındaki pazarlarda odaklı fırsat analizi yap | Satış coğrafi olarak yoğunlaşmış durumda | Ülke bazında AOV, tekrar satın alma, iptal oranı | Kur/fiyat/vergi farklarını doğrulamadan karşılaştırma yapma |
| P3 | Veri toplama kapsamını maliyet ve iptal nedeni ile genişlet | Kaynakta COGS ve neden kodu yok | Brüt marj, neden-kod kapsaması, veri tamlığı | Net satışı kâr olarak etiketleme |

## 30 günlük uygulama planı

1. İlk hafta: ürün ve operasyon ekipleriyle iptal neden kodlarını tanımla; veri sözlüğünü onaylat.
2. İkinci hafta: yüksek iptal tutarlı ilk ürünler için sipariş örneklemi ve süreç incelemesi yap.
3. Üçüncü hafta: “At risk” müşteri grubunda küçük, kontrollü bir iletişim deneyi başlat.
4. Dördüncü hafta: KPI sonuçlarını, veri kalitesini ve kararları aynı yönetici toplantısında gözden geçir.
"""


def write_markdown(text: str, path: Path) -> None:
    path.write_text(text, encoding="utf-8")
