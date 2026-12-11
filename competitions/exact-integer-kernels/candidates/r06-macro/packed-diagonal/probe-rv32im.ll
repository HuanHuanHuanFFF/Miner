define dso_local i32 @ordinary17(i32 %x, i32 %y) {
entry:
  %p = mul i32 %x, %y
  %word = lshr i32 %p, 15
  ret i32 %word
}

define dso_local i32 @negacyclic17(i32 %x, i32 %y) {
entry:
  %x64 = zext i32 %x to i64
  %y64 = zext i32 %y to i64
  %p64 = mul i64 %x64, %y64
  %lo = trunc i64 %p64 to i32
  %upper = lshr i64 %p64, 32
  %hi = trunc i64 %upper to i32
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
  %x64 = zext i32 %x to i64
  %y64 = zext i32 393217 to i64
  %p64 = mul i64 %x64, %y64
  %lo = trunc i64 %p64 to i32
  %upper = lshr i64 %p64, 32
  %hi = trunc i64 %upper to i32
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
  %x64 = zext i32 %x to i64
  %y64 = zext i32 %y to i64
  %p64 = mul i64 %x64, %y64
  %lo = trunc i64 %p64 to i32
  %upper = lshr i64 %p64, 32
  %hi = trunc i64 %upper to i32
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
