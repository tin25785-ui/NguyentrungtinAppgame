$suits = @{ 'spades' = 'S'; 'clubs' = 'C'; 'diamonds' = 'D'; 'hearts' = 'H' }
$values = @{
    '2' = '2'; '3' = '3'; '4' = '4'; '5' = '5'; '6' = '6'; '7' = '7'; '8' = '8'; '9' = '9'; '10' = '0'
    'J' = 'J'; 'Q' = 'Q'; 'K' = 'K'; 'A' = 'A'
}

$baseUrl = "https://deckofcardsapi.com/static/img/"

foreach ($val in $values.GetEnumerator()) {
    foreach ($suit in $suits.GetEnumerator()) {
        $filename = "$($val.Value)$($suit.Value).png"
        $url = "$baseUrl$filename"
        $savePath = "assets/cards/$($suit.Key)_$($val.Key).png"
        
        try {
            Invoke-WebRequest -Uri $url -OutFile $savePath -ErrorAction Stop
        } catch {
            Write-Host "Failed to download $filename"
        }
    }
}

try {
    Invoke-WebRequest -Uri "https://deckofcardsapi.com/static/img/back.png" -OutFile "assets/cards/back_dark.png" -ErrorAction Stop
    Write-Host "Downloaded back.png"
} catch {
    Write-Host "Failed to download back card"
}
