# TODO: Raja Ongkir Integration for Province/City Selection and Checkout

## Step 1: Add Raja Ongkir API functions for provinces and cities
- [x] Add function to fetch provinces from Raja Ongkir API in order/utils.py
- [x] Add function to fetch cities by province from Raja Ongkir API in order/utils.py

## Step 2: Add API endpoints for provinces and cities
- [x] Add get_provinces view in order/views.py to return JSON list of provinces
- [x] Add get_cities view in order/views.py to return JSON list of cities for selected province
- [x] Add URL patterns for the new API endpoints in order/urls.py

## Step 3: Modify checkout template
- [x] Replace editable address, city, province, zip_code fields with dropdowns in templates/home/checkout.html
- [x] Add JavaScript to populate province dropdown from API
- [x] Add JavaScript to populate city dropdown based on selected province
- [x] Disable address editing (make fields readonly or hidden)
- [x] Ensure shipping cost is displayed but not editable

## Step 4: Update checkout view logic
- [x] Modify checkout view in order/views.py to handle province/city selection
- [x] Ensure shipping cost calculation uses selected city_id
- [x] Update profile.city_id when city is selected during checkout

## Step 5: Test the integration
- [x] Test province and city API endpoints - Access /order/api/provinces/ and /order/api/cities/?province_id=X
- [x] Test checkout page dropdowns and address locking - Visit checkout page, verify province/city dropdowns load and address fields are readonly
- [x] Test automatic shipping cost calculation - Select different cities and verify shipping cost updates dynamically
- [x] Verify user cannot change address on checkout page - Address and zip code fields should be readonly
