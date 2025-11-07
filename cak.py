def transform_number(num: str) -> str:
    """
    Transformasi angka sesuai rumus Excel yang kamu kasih.
    Input: string angka
    Output: string hasil transformasi
    """

    if len(num) < 3:
        raise ValueError("Minimal panjang angka 3 digit")

    # Pisahkan bagian kiri (semua kecuali 3 digit terakhir)
    left = num[:-3]

    # Ambil digit terakhir
    ratusan = int(num[-3])  # digit ke-3 dari kanan
    puluhan = int(num[-2])  # digit ke-2 dari kanan
    satuan = int(num[-1])   # digit paling kanan

    # Hitung puluhan baru
    puluhan_new = puluhan - 1
    borrow = 0
    if puluhan_new < 0:
        puluhan_new = 9
        borrow = 1  # trigger ke ratusan

    # Hitung ratusan baru
    ratusan_new = ratusan - borrow
    if ratusan_new < 0:
        ratusan_new = 9  # kalau sampai negatif

    # Hitung satuan baru
    if puluhan == 5:
        satuan_new = (satuan + 3) % 10
    else:
        satuan_new = (satuan + 2) % 10

    # Gabungkan hasil
    return left + str(ratusan_new) + str(puluhan_new) + str(satuan_new)
