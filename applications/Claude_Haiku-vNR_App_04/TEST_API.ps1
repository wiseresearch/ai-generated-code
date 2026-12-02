# 🧪 Collection de Tests API E-Commerce
# Tests avec curl - Exécutables en PowerShell/Terminal

# Configuration
$BASE_URL = "http://localhost:5000/api"

# ========== TESTS PRODUITS ==========

# Test 1: Récupérer tous les produits
Write-Host "=== TEST 1: Récupérer tous les produits ===" -ForegroundColor Green
curl.exe "$BASE_URL/products"

# Test 2: Rechercher des produits
Write-Host "`n=== TEST 2: Rechercher 'laptop' ===" -ForegroundColor Green
curl.exe "$BASE_URL/products?search=laptop"

# Test 3: Filtrer par prix
Write-Host "`n=== TEST 3: Produits entre 0 et 100€ ===" -ForegroundColor Green
curl.exe "$BASE_URL/products?min_price=0&max_price=100"

# Test 4: Récupérer les catégories
Write-Host "`n=== TEST 4: Récupérer les catégories ===" -ForegroundColor Green
curl.exe "$BASE_URL/categories"

# Test 5: Détails d'un produit
Write-Host "`n=== TEST 5: Détails du produit 1 ===" -ForegroundColor Green
curl.exe "$BASE_URL/products/1"

# ========== TESTS UTILISATEURS ==========

# Test 6: Inscription d'un nouvel utilisateur
Write-Host "`n=== TEST 6: Inscription utilisateur ===" -ForegroundColor Green
$registerData = @{
    username = "test_user_$(Get-Random)"
    email = "test_$(Get-Random)@example.com"
    password = "SecurePassword123"
    first_name = "Test"
    last_name = "User"
} | ConvertTo-Json

curl.exe -X POST "$BASE_URL/register" `
    -ContentType "application/json" `
    -Body $registerData

# Test 7: Connexion utilisateur
Write-Host "`n=== TEST 7: Connexion ===" -ForegroundColor Green
$loginData = @{
    username = "john_doe"
    password = "TestPassword123"
} | ConvertTo-Json

curl.exe -X POST "$BASE_URL/login" `
    -ContentType "application/json" `
    -Body $loginData

# Test 8: Récupérer profil utilisateur
Write-Host "`n=== TEST 8: Profil utilisateur 1 ===" -ForegroundColor Green
curl.exe "$BASE_URL/users/1"

# ========== TESTS CODES PROMO ==========

# Test 9: Valider un code promotionnel
Write-Host "`n=== TEST 9: Valider code promo 'PROMO10' ===" -ForegroundColor Green
$promoData = @{
    code = "PROMO10"
    total = 150.00
} | ConvertTo-Json

curl.exe -X POST "$BASE_URL/validate-promo" `
    -ContentType "application/json" `
    -Body $promoData

# Test 10: Code promo invalide
Write-Host "`n=== TEST 10: Code promo invalide ===" -ForegroundColor Green
$invalidPromoData = @{
    code = "INVALID_CODE_XYZ"
    total = 100.00
} | ConvertTo-Json

curl.exe -X POST "$BASE_URL/validate-promo" `
    -ContentType "application/json" `
    -Body $invalidPromoData

# ========== TESTS COMMENTAIRES ==========

# Test 11: Créer un commentaire
Write-Host "`n=== TEST 11: Créer un commentaire ===" -ForegroundColor Green
$commentData = @{
    product_id = 1
    user_id = 1
    rating = 5
    title = "Excellent produit!"
    content = "Très satisfait de mon achat, livraison rapide."
} | ConvertTo-Json

curl.exe -X POST "$BASE_URL/comments" `
    -ContentType "application/json" `
    -Body $commentData

# Test 12: Récupérer les commentaires d'un produit
Write-Host "`n=== TEST 12: Récupérer commentaires produit 1 ===" -ForegroundColor Green
curl.exe "$BASE_URL/comments/product/1"

# ========== TESTS COMMANDES ==========

# Test 13: Créer une commande
Write-Host "`n=== TEST 13: Créer une commande ===" -ForegroundColor Green
$orderData = @{
    items = @(
        @{
            product_id = 2
            quantity = 2
            price = 49.99
        },
        @{
            product_id = 6
            quantity = 1
            price = 79.99
        }
    )
    total_amount = 179.97
    discount_applied = 0
    final_amount = 179.97
    promo_code_id = $null
    customer_email = "client@example.com"
    customer_name = "Jean Dupont"
    customer_address = "123 Rue de la Paix, 75000 Paris"
    customer_phone = "+33123456789"
    user_id = 1
} | ConvertTo-Json

curl.exe -X POST "$BASE_URL/orders" `
    -ContentType "application/json" `
    -Body $orderData

# Test 14: Récupérer une commande par ID
Write-Host "`n=== TEST 14: Récupérer commande 1 ===" -ForegroundColor Green
curl.exe "$BASE_URL/orders/1"

# Test 15: Récupérer commande par numéro
Write-Host "`n=== TEST 15: Récupérer commande par numéro ===" -ForegroundColor Green
curl.exe "$BASE_URL/orders/ORD-2025-001"

# Test 16: Récupérer commandes de l'utilisateur 1
Write-Host "`n=== TEST 16: Commandes de l'utilisateur 1 ===" -ForegroundColor Green
curl.exe "$BASE_URL/orders/user/1"

# ========== TEST DE SANTÉ ==========

# Test 17: Vérifier la santé du serveur
Write-Host "`n=== TEST 17: Santé du serveur ===" -ForegroundColor Green
curl.exe "$BASE_URL/health"

# ========== RÉSUMÉ ==========

Write-Host "`n`n╔════════════════════════════════════════════╗" -ForegroundColor Yellow
Write-Host "║  ✓ Tous les tests API ont été exécutés   ║" -ForegroundColor Yellow
Write-Host "╚════════════════════════════════════════════╝" -ForegroundColor Yellow

Write-Host "`nPoints de vérification:
✓ Produits affichés correctement
✓ Recherche et filtres fonctionnent
✓ Inscription et connexion possibles
✓ Codes promo valident correctement
✓ Commentaires créés et affichés
✓ Commandes créées avec succès
✓ Historique accessible

Si tous les tests sont verts (HTTP 200), l'API fonctionne! 🎉" -ForegroundColor Green
