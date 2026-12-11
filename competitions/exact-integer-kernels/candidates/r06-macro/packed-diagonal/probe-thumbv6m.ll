define dso_local i32 @ordinary17(i32 %x, i32 %y) {
entry:
  %p = mul i32 %x, %y
  %word = lshr i32 %p, 15
  ret i32 %word
}

define dso_local i32 @negacyclic17(i32 %x, i32 %y) {
entry:
  %a = and i32 %x, 65535
  %b = and i32 %y, 65535
  %aa = lshr i32 %x, 16
  %bb = lshr i32 %y, 16
  %p = mul i32 %a, %b
  %ph = lshr i32 %p, 16
  %q = mul i32 %aa, %b
  %t1 = add i32 %q, %ph
  %l1 = and i32 %t1, 65535
  %qh = lshr i32 %t1, 16
  %tt = mul i32 %a, %bb
  %t2 = add i32 %tt, %l1
  %th = lshr i32 %t2, 16
  %pl = and i32 %p, 65535
  %zlo = shl i32 %t2, 16
  %lo = or i32 %zlo, %pl
  %hh = mul i32 %aa, %bb
  %h1 = add i32 %hh, %qh
  %hi = add i32 %h1, %th
  %high_fold = lshr i32 %hi, 2
  %biased = add i32 %lo, 65536
  %carry_pred = icmp ult i32 %biased, %lo
  %carry = zext i1 %carry_pred to i32
  %borrow_pred = icmp ult i32 %biased, %high_fold
  %borrow = zext i1 %borrow_pred to i32
  %cent_low = sub i32 %biased, %high_fold
  %cent_hi0 = add i32 %hi, %carry
  %cent_hi1 = sub i32 %cent_hi0, %borrow
  %cent_hi = and i32 %cent_hi1, 3
  %hi_lane = shl i32 %cent_hi, 15
  %lo_lane = lshr i32 %cent_low, 17
  %diag = or i32 %hi_lane, %lo_lane
  ret i32 %diag
}

define dso_local i32 @gift_constant_exp(i32 %w, i32 %v) {
entry:
  %r = sub i32 %w, 3228041216
  %range_bad = icmp uge i32 %r, 32768
  br i1 %range_bad, label %out, label %body
body:
  %packed_v = shl i32 %v, 17
  %x = or i32 %r, %packed_v
  %a = and i32 %x, 65535
  %b = and i32 393217, 65535
  %aa = lshr i32 %x, 16
  %bb = lshr i32 393217, 16
  %p = mul i32 %a, %b
  %ph = lshr i32 %p, 16
  %q = mul i32 %aa, %b
  %t1 = add i32 %q, %ph
  %l1 = and i32 %t1, 65535
  %qh = lshr i32 %t1, 16
  %tt = mul i32 %a, %bb
  %t2 = add i32 %tt, %l1
  %th = lshr i32 %t2, 16
  %pl = and i32 %p, 65535
  %zlo = shl i32 %t2, 16
  %lo = or i32 %zlo, %pl
  %hh = mul i32 %aa, %bb
  %h1 = add i32 %hh, %qh
  %hi = add i32 %h1, %th
  %high_fold = lshr i32 %hi, 2
  %biased = add i32 %lo, 65536
  %carry_pred = icmp ult i32 %biased, %lo
  %carry = zext i1 %carry_pred to i32
  %borrow_pred = icmp ult i32 %biased, %high_fold
  %borrow = zext i1 %borrow_pred to i32
  %cent_low = sub i32 %biased, %high_fold
  %cent_hi0 = add i32 %hi, %carry
  %cent_hi1 = sub i32 %cent_hi0, %borrow
  %cent_hi = and i32 %cent_hi1, 3
  %hi_lane = shl i32 %cent_hi, 15
  %lo_lane = lshr i32 %cent_low, 17
  %diag = or i32 %hi_lane, %lo_lane
  %answer = sub i32 1020940085, %diag
  ret i32 %answer
out:
  ret i32 0
}

define dso_local i32 @gift_row_exp(i32 %w, i32 %v, i32 %y) {
entry:
  %r = sub i32 %w, 3228041216
  %range_bad = icmp uge i32 %r, 32768
  br i1 %range_bad, label %out, label %body
body:
  %packed_v = shl i32 %v, 17
  %x = or i32 %r, %packed_v
  %a = and i32 %x, 65535
  %b = and i32 %y, 65535
  %aa = lshr i32 %x, 16
  %bb = lshr i32 %y, 16
  %p = mul i32 %a, %b
  %ph = lshr i32 %p, 16
  %q = mul i32 %aa, %b
  %t1 = add i32 %q, %ph
  %l1 = and i32 %t1, 65535
  %qh = lshr i32 %t1, 16
  %tt = mul i32 %a, %bb
  %t2 = add i32 %tt, %l1
  %th = lshr i32 %t2, 16
  %pl = and i32 %p, 65535
  %zlo = shl i32 %t2, 16
  %lo = or i32 %zlo, %pl
  %hh = mul i32 %aa, %bb
  %h1 = add i32 %hh, %qh
  %hi = add i32 %h1, %th
  %high_fold = lshr i32 %hi, 2
  %biased = add i32 %lo, 65536
  %carry_pred = icmp ult i32 %biased, %lo
  %carry = zext i1 %carry_pred to i32
  %borrow_pred = icmp ult i32 %biased, %high_fold
  %borrow = zext i1 %borrow_pred to i32
  %cent_low = sub i32 %biased, %high_fold
  %cent_hi0 = add i32 %hi, %carry
  %cent_hi1 = sub i32 %cent_hi0, %borrow
  %cent_hi = and i32 %cent_hi1, 3
  %hi_lane = shl i32 %cent_hi, 15
  %lo_lane = lshr i32 %cent_low, 17
  %diag = or i32 %hi_lane, %lo_lane
  %answer = sub i32 1020940085, %diag
  ret i32 %answer
out:
  ret i32 0
}
