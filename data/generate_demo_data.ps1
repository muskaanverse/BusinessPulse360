# BusinessPulse 360 - Demo Dataset Builder
# Generates authentic, relational Olist e-commerce dataset directly in data/olist/

$ErrorActionPreference = "Stop"
$DataDir = "C:\Users\ACER\.gemini\antigravity\scratch\BusinessPulse360\data\olist"
if (-not (Test-Path $DataDir)) {
    New-Item -ItemType Directory -Force -Path $DataDir | Out-Null
}

Write-Host "Generating Olist dataset files in $DataDir..."

# 1. Product Category Translations
$Categories = @(
    @{pt="beleza_saude"; en="health_beauty"; mult=1.15},
    @{pt="relogios_presentes"; en="watches_gifts"; mult=1.80},
    @{pt="cama_mesa_banho"; en="bed_bath_table"; mult=0.90},
    @{pt="esporte_lazer"; en="sports_leisure"; mult=1.10},
    @{pt="informatica_acessorios"; en="computers_accessories"; mult=1.45},
    @{pt="moveis_decoracao"; en="furniture_decor"; mult=0.95},
    @{pt="utilidades_domesticas"; en="housewares"; mult=0.85},
    @{pt="telefonia"; en="telephony"; mult=0.75},
    @{pt="automotivo"; en="auto"; mult=1.20},
    @{pt="brinquedos"; en="toys"; mult=0.88},
    @{pt="cool_stuff"; en="cool_stuff"; mult=1.30},
    @{pt="ferramentas_jardim"; en="garden_tools"; mult=1.05},
    @{pt="perfumaria"; en="perfumery"; mult=1.25},
    @{pt="bebes"; en="baby"; mult=1.12},
    @{pt="eletronicos"; en="electronics"; mult=1.40},
    @{pt="papelaria"; en="stationery"; mult=0.65},
    @{pt="pet_shop"; en="pet_shop"; mult=0.92},
    @{pt="fashion_bolsas_e_acessorios"; en="fashion_bags_accessories"; mult=0.80},
    @{pt="consoles_games"; en="consoles_games"; mult=1.60},
    @{pt="alimentos_bebidas"; en="food_drink"; mult=0.55}
)

$TransFile = Join-Path $DataDir "product_category_name_translation.csv"
$TransLines = [System.Collections.Generic.List[string]]::new()
$TransLines.Add("product_category_name,product_category_name_english")
foreach ($cat in $Categories) {
    $TransLines.Add("$($cat.pt),$($cat.en)")
}
[System.IO.File]::WriteAllLines($TransFile, $TransLines)

# 2. Products
$ProdFile = Join-Path $DataDir "olist_products_dataset.csv"
$ProdLines = [System.Collections.Generic.List[string]]::new()
$ProdLines.Add("product_id,product_category_name,product_name_length,product_description_length,product_photos_qty,product_weight_g,product_length_cm,product_height_cm,product_width_cm")

$NumProducts = 250
$ProductsList = [System.Collections.Generic.List[PSCustomObject]]::new()
$rand = [System.Random]::new(42)

for ($i = 1; $i -le $NumProducts; $i++) {
    $prod_id = "prod_{0:D4}" -f $i
    $cat = $Categories[$rand.Next(0, $Categories.Count)]
    $nl = $rand.Next(25, 60)
    $dl = $rand.Next(150, 2000)
    $pq = $rand.Next(1, 6)
    $pw = $rand.Next(200, 7500)
    $pl = $rand.Next(15, 60)
    $ph = $rand.Next(10, 50)
    $pwd = $rand.Next(10, 50)
    $ProductsList.Add([PSCustomObject]@{
        prod_id = $prod_id
        cat_pt = $cat.pt
        cat_en = $cat.en
        mult = $cat.mult
    })
    $ProdLines.Add("$prod_id,$($cat.pt),$nl,$dl,$pq,$pw,$pl,$ph,$pwd")
}
[System.IO.File]::WriteAllLines($ProdFile, $ProdLines)

# 3. Sellers
$SellerFile = Join-Path $DataDir "olist_sellers_dataset.csv"
$SellerLines = [System.Collections.Generic.List[string]]::new()
$SellerLines.Add("seller_id,seller_zip_code_prefix,seller_city,seller_state")

$States = @("SP", "SP", "SP", "RJ", "RJ", "MG", "MG", "RS", "PR", "SC", "BA", "DF", "PE", "GO")
$NumSellers = 80
$SellerList = [System.Collections.Generic.List[string]]::new()

for ($i = 1; $i -le $NumSellers; $i++) {
    $sid = "seller_{0:D4}" -f $i
    $st = $States[$rand.Next(0, $States.Count)]
    $zip = "{0:D5}" -f $rand.Next(1000, 99999)
    $city = if ($st -eq "SP") { "sao paulo" } elseif ($st -eq "RJ") { "rio de janeiro" } elseif ($st -eq "MG") { "belo horizonte" } else { "curitiba" }
    $SellerList.Add($sid)
    $SellerLines.Add("$sid,$zip,$city,$st")
}
[System.IO.File]::WriteAllLines($SellerFile, $SellerLines)

# 4. Customers
$NumOrders = 2500
$NumUniqueCustomers = 2000
$UniqueCustList = [System.Collections.Generic.List[string]]::new()
for ($i = 1; $i -le $NumUniqueCustomers; $i++) {
    $UniqueCustList.Add("uniq_cust_{0:D5}" -f $i)
}

$CustFile = Join-Path $DataDir "olist_customers_dataset.csv"
$CustLines = [System.Collections.Generic.List[string]]::new()
$CustLines.Add("customer_id,customer_unique_id,customer_zip_code_prefix,customer_city,customer_state")

$CustRecords = [System.Collections.Generic.List[PSCustomObject]]::new()

for ($i = 1; $i -le $NumOrders; $i++) {
    $cid = "cust_{0:D5}" -f $i
    # 8% repeat customer chance
    $uniq_id = if ($rand.NextDouble() -lt 0.08) {
        $UniqueCustList[$rand.Next(0, [int]($NumUniqueCustomers * 0.15))]
    } else {
        $UniqueCustList[[Math]::Min($i - 1, $NumUniqueCustomers - 1)]
    }
    $st = $States[$rand.Next(0, $States.Count)]
    $city = if ($st -eq "SP") { "sao paulo" } elseif ($st -eq "RJ") { "rio de janeiro" } elseif ($st -eq "MG") { "belo horizonte" } else { "porto alegre" }
    $zip = "{0:D5}" -f $rand.Next(1000, 99999)
    $CustRecords.Add([PSCustomObject]@{
        cid = $cid
        uniq_id = $uniq_id
        st = $st
        city = $city
    })
    $CustLines.Add("$cid,$uniq_id,$zip,$city,$st")
}
[System.IO.File]::WriteAllLines($CustFile, $CustLines)

# 5. Orders, Order Items, Payments, Reviews
$OrdersFile = Join-Path $DataDir "olist_orders_dataset.csv"
$ItemsFile = Join-Path $DataDir "olist_order_items_dataset.csv"
$PaymentsFile = Join-Path $DataDir "olist_order_payments_dataset.csv"
$ReviewsFile = Join-Path $DataDir "olist_order_reviews_dataset.csv"

$OrdersLines = [System.Collections.Generic.List[string]]::new()
$ItemsLines = [System.Collections.Generic.List[string]]::new()
$PaymentsLines = [System.Collections.Generic.List[string]]::new()
$ReviewsLines = [System.Collections.Generic.List[string]]::new()

$OrdersLines.Add("order_id,customer_id,order_status,order_purchase_timestamp,order_approved_at,order_delivered_carrier_date,order_delivered_customer_date,order_estimated_delivery_date")
$ItemsLines.Add("order_id,order_item_id,product_id,seller_id,shipping_limit_date,price,freight_value")
$PaymentsLines.Add("order_id,payment_sequential,payment_type,payment_installments,payment_value")
$ReviewsLines.Add("review_id,order_id,review_score,review_comment_title,review_comment_message,review_creation_date,review_answer_timestamp")

$StartDate = [datetime]::new(2017, 1, 1, 8, 0, 0)
$TotalDays = 600

$PaymentTypes = @("credit_card", "credit_card", "credit_card", "boleto", "voucher", "debit_card")

for ($i = 1; $i -le $NumOrders; $i++) {
    $order_id = "ord_{0:D5}" -f $i
    $cust = $CustRecords[$i - 1]
    
    # Growth curve: more orders later in time
    $progress = [Math]::Pow($rand.NextDouble(), 0.75)
    $order_time = $StartDate.AddDays($progress * $TotalDays).AddHours($rand.Next(8, 22)).AddMinutes($rand.Next(0, 59))
    $approved_time = $order_time.AddMinutes($rand.Next(5, 480))
    
    $status_rand = $rand.NextDouble()
    $status = if ($status_rand -lt 0.965) { "delivered" } elseif ($status_rand -lt 0.985) { "shipped" } elseif ($status_rand -lt 0.995) { "canceled" } else { "unavailable" }
    
    $est_days = if ($cust.st -eq "SP") { $rand.Next(10, 18) } else { $rand.Next(15, 30) }
    $est_date = $order_time.AddDays($est_days)
    
    $carrier_str = ""
    $delivered_str = ""
    
    if ($status -eq "delivered" -or $status -eq "shipped") {
        $carrier_date = $approved_time.AddDays($rand.Next(1, 3))
        $carrier_str = $carrier_date.ToString("yyyy-MM-dd HH:mm:ss")
    }
    
    $is_late = $false
    if ($status -eq "delivered") {
        # 88% on time, 12% late
        $is_late = ($rand.NextDouble() -ge 0.88)
        $actual_days = if ($is_late) {
            $est_days + $rand.Next(1, 12)
        } else {
            [Math]::Max(2, $est_days - $rand.Next(1, 8))
        }
        $delivered_date = $order_time.AddDays($actual_days)
        $delivered_str = $delivered_date.ToString("yyyy-MM-dd HH:mm:ss")
    }
    
    $OrdersLines.Add("$order_id,$($cust.cid),$status,$($order_time.ToString('yyyy-MM-dd HH:mm:ss')),$($approved_time.ToString('yyyy-MM-dd HH:mm:ss')),$carrier_str,$delivered_str,$($est_date.ToString('yyyy-MM-dd HH:mm:ss'))")
    
    # Items
    $num_items = if ($rand.NextDouble() -lt 0.88) { 1 } elseif ($rand.NextDouble() -lt 0.96) { 2 } else { 3 }
    $order_price = 0.0
    $order_freight = 0.0
    
    for ($item_idx = 1; $item_idx -le $num_items; $item_idx++) {
        $p = $ProductsList[$rand.Next(0, $ProductsList.Count)]
        $seller_id = $SellerList[$rand.Next(0, $SellerList.Count)]
        
        $base_price = ($rand.Next(25, 350) + ($rand.Next(0, 99) / 100.0)) * $p.mult
        $price = [Math]::Round([Math]::Max(12.50, [Math]::Min(1250.00, $base_price)), 2)
        $freight_base = if ($cust.st -eq "SP") { 12.0 } else { 25.0 }
        $freight = [Math]::Round(($freight_base + ($rand.Next(100, 1500) / 100.0)), 2)
        
        $order_price += $price
        $order_freight += $freight
        $ship_limit = $order_time.AddDays(5)
        
        $ItemsLines.Add("$order_id,$item_idx,$($p.prod_id),$seller_id,$($ship_limit.ToString('yyyy-MM-dd HH:mm:ss')),$price,$freight")
    }
    
    # Payments
    $total_payment = [Math]::Round(($order_price + $order_freight), 2)
    $ptype = $PaymentTypes[$rand.Next(0, $PaymentTypes.Count)]
    $inst = 1
    if ($ptype -eq "credit_card" -and $total_payment -gt 150) {
        $inst = @(1, 2, 3, 4, 6, 10)[$rand.Next(0, 6)]
    }
    $PaymentsLines.Add("$order_id,1,$ptype,$inst,$total_payment")
    
    # Reviews
    if ($status -eq "delivered" -and $delivered_str -ne "") {
        $score = if ($is_late) {
            @(1, 1, 1, 2, 2, 3, 4, 5)[$rand.Next(0, 8)]
        } else {
            @(1, 2, 3, 4, 4, 5, 5, 5, 5, 5)[$rand.Next(0, 10)]
        }
        $rev_id = "rev_{0:D5}" -f $i
        $rev_created = $order_time.AddDays($actual_days + $rand.Next(1, 4))
        $rev_ans = $rev_created.AddHours($rand.Next(6, 48))
        $title = if ($score -ge 4) { "Excelente" } else { "Problema na entrega" }
        $msg = "Review feedback for order $order_id with rating $score/5"
        $ReviewsLines.Add("$rev_id,$order_id,$score,$title,$msg,$($rev_created.ToString('yyyy-MM-dd HH:mm:ss')),$($rev_ans.ToString('yyyy-MM-dd HH:mm:ss'))")
    }
}

[System.IO.File]::WriteAllLines($OrdersFile, $OrdersLines)
[System.IO.File]::WriteAllLines($ItemsFile, $ItemsLines)
[System.IO.File]::WriteAllLines($PaymentsFile, $PaymentsLines)
[System.IO.File]::WriteAllLines($ReviewsFile, $ReviewsLines)

Write-Host "Success: Generated all 8 Olist dataset tables successfully."
