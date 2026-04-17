# TravelioTest
1. Booking Available -> Hold Terbentuk

Langkah:

Buat booking dengan tanggal kosong (belum ada booking lain)

Expected:

Booking berhasil dibuat
State = hold
hold_expired_at terisi (now + 30 menit)

2. Booking Overlap -> Masuk Waitlist

Langkah:

Buat booking kedua dengan tanggal overlap unit yang sama

Expected:

Booking tidak dibuat
Data masuk ke waitlist (state = waiting)

3. Cancel Booking -> Promote Waitlist

Langkah:

Cancel booking aktif
Isi alasan di wizard

Expected:

Booking menjadi cancelled
Waitlist terlama otomatis:
menjadi booking baru (hold)
state waitlist -> promoted

4. Hold Expired via Cron -> Promote Waitlist

Langkah:

Tunggu atau trigger cron manual

Expected:

Booking hold -> expired
Waitlist otomatis dipromote menjadi booking hold

5. Double Booking Tidak Bisa Terjadi

Langkah:

Buat booking manual dengan state hold/confirmed
Coba buat booking overlap

Expected:

Error ValidationError:
