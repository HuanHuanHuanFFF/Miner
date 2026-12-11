define dso_local i64 @pair_tanh(i32 %w) {
entry:
  %mag = and i32 %w, 2147483647
  %off = sub i32 %mag, 1015021568
  %outside = icmp uge i32 %off, 67108864
  br i1 %outside, label %miss, label %body
body:
  %e = lshr i32 %off, 23
  %shift = add i32 %e, 1
  %man = and i32 %off, 8388607
  %sig = or i32 %man, 8388608
  %v = shl i32 %sig, %shift
  %V_a64 = zext i32 %v to i64
  %V_b64 = zext i32 %v to i64
  %V_prod = mul i64 %V_a64, %V_b64
  %V_hi = lshr i64 %V_prod, 32
  %V = trunc i64 %V_hi to i32
  %e_mul3_a64 = zext i32 7977 to i64
  %e_mul3_b64 = zext i32 %V to i64
  %e_mul3_prod = mul i64 %e_mul3_a64, %e_mul3_b64
  %e_mul3_hi = lshr i64 %e_mul3_prod, 32
  %e_mul3 = trunc i64 %e_mul3_hi to i32
  %e_sum3 = add i32 %e_mul3, 1974272
  %e_mul2_a64 = zext i32 %e_sum3 to i64
  %e_mul2_b64 = zext i32 %V to i64
  %e_mul2_prod = mul i64 %e_mul2_a64, %e_mul2_b64
  %e_mul2_hi = lshr i64 %e_mul2_prod, 32
  %e_mul2 = trunc i64 %e_mul2_hi to i32
  %e_sum2 = add i32 %e_mul2, 67372036
  %e_mul1_a64 = zext i32 %e_sum2 to i64
  %e_mul1_b64 = zext i32 %V to i64
  %e_mul1_prod = mul i64 %e_mul1_a64, %e_mul1_b64
  %e_mul1_hi = lshr i64 %e_mul1_prod, 32
  %e_mul1 = trunc i64 %e_mul1_hi to i32
  %e_sum1 = add i32 %e_mul1, 589505315
  %e_mul0_a64 = zext i32 %e_sum1 to i64
  %e_mul0_b64 = zext i32 %V to i64
  %e_mul0_prod = mul i64 %e_mul0_a64, %e_mul0_b64
  %e_mul0_hi = lshr i64 %e_mul0_prod, 32
  %e_mul0 = trunc i64 %e_mul0_hi to i32
  %e_sum0 = add i32 %e_mul0, 1073741824
  %d_mul3_a64 = zext i32 358959 to i64
  %d_mul3_b64 = zext i32 %V to i64
  %d_mul3_prod = mul i64 %d_mul3_a64, %d_mul3_b64
  %d_mul3_hi = lshr i64 %d_mul3_prod, 32
  %d_mul3 = trunc i64 %d_mul3_hi to i32
  %d_sum3 = add i32 %d_mul3, 27639810
  %d_mul2_a64 = zext i32 %d_sum3 to i64
  %d_mul2_b64 = zext i32 %V to i64
  %d_mul2_prod = mul i64 %d_mul2_a64, %d_mul2_b64
  %d_mul2_hi = lshr i64 %d_mul2_prod, 32
  %d_mul2 = trunc i64 %d_mul2_hi to i32
  %d_sum2 = add i32 %d_mul2, 471604252
  %d_mul1_a64 = zext i32 %d_sum2 to i64
  %d_mul1_b64 = zext i32 %V to i64
  %d_mul1_prod = mul i64 %d_mul1_a64, %d_mul1_b64
  %d_mul1_hi = lshr i64 %d_mul1_prod, 32
  %d_mul1 = trunc i64 %d_mul1_hi to i32
  %d_sum1 = add i32 %d_mul1, 2021161080
  %d_mul0_a64 = zext i32 %d_sum1 to i64
  %d_mul0_b64 = zext i32 %V to i64
  %d_mul0_prod = mul i64 %d_mul0_a64, %d_mul0_b64
  %d_mul0_hi = lshr i64 %d_mul0_prod, 32
  %d_mul0 = trunc i64 %d_mul0_hi to i32
  %d_sum0 = add i32 %d_mul0, 1073741824
  %p_half_a64 = zext i32 %e_sum0 to i64
  %p_half_b64 = zext i32 %v to i64
  %p_half_prod = mul i64 %p_half_a64, %p_half_b64
  %p_half_hi = lshr i64 %p_half_prod, 32
  %p_half = trunc i64 %p_half_hi to i32
  %p = shl i32 %p_half, 1
  %lo = zext i32 %p to i64
  %hi = zext i32 %d_sum0 to i64
  %hiword = shl i64 %hi, 32
  %pair = or i64 %lo, %hiword
  ret i64 %pair
miss:
  ret i64 0
}

define dso_local i64 @pair_sigmoid(i32 %w) {
entry:
  %mag = and i32 %w, 2147483647
  %off = sub i32 %mag, 1023410176
  %outside = icmp uge i32 %off, 67108864
  br i1 %outside, label %miss, label %body
body:
  %e = lshr i32 %off, 23
  %shift = add i32 %e, 1
  %man = and i32 %off, 8388607
  %sig = or i32 %man, 8388608
  %v = shl i32 %sig, %shift
  %V_a64 = zext i32 %v to i64
  %V_b64 = zext i32 %v to i64
  %V_prod = mul i64 %V_a64, %V_b64
  %V_hi = lshr i64 %V_prod, 32
  %V = trunc i64 %V_hi to i32
  %e_mul3_a64 = zext i32 7977 to i64
  %e_mul3_b64 = zext i32 %V to i64
  %e_mul3_prod = mul i64 %e_mul3_a64, %e_mul3_b64
  %e_mul3_hi = lshr i64 %e_mul3_prod, 32
  %e_mul3 = trunc i64 %e_mul3_hi to i32
  %e_sum3 = add i32 %e_mul3, 1974272
  %e_mul2_a64 = zext i32 %e_sum3 to i64
  %e_mul2_b64 = zext i32 %V to i64
  %e_mul2_prod = mul i64 %e_mul2_a64, %e_mul2_b64
  %e_mul2_hi = lshr i64 %e_mul2_prod, 32
  %e_mul2 = trunc i64 %e_mul2_hi to i32
  %e_sum2 = add i32 %e_mul2, 67372036
  %e_mul1_a64 = zext i32 %e_sum2 to i64
  %e_mul1_b64 = zext i32 %V to i64
  %e_mul1_prod = mul i64 %e_mul1_a64, %e_mul1_b64
  %e_mul1_hi = lshr i64 %e_mul1_prod, 32
  %e_mul1 = trunc i64 %e_mul1_hi to i32
  %e_sum1 = add i32 %e_mul1, 589505315
  %e_mul0_a64 = zext i32 %e_sum1 to i64
  %e_mul0_b64 = zext i32 %V to i64
  %e_mul0_prod = mul i64 %e_mul0_a64, %e_mul0_b64
  %e_mul0_hi = lshr i64 %e_mul0_prod, 32
  %e_mul0 = trunc i64 %e_mul0_hi to i32
  %e_sum0 = add i32 %e_mul0, 1073741824
  %d_mul3_a64 = zext i32 358959 to i64
  %d_mul3_b64 = zext i32 %V to i64
  %d_mul3_prod = mul i64 %d_mul3_a64, %d_mul3_b64
  %d_mul3_hi = lshr i64 %d_mul3_prod, 32
  %d_mul3 = trunc i64 %d_mul3_hi to i32
  %d_sum3 = add i32 %d_mul3, 27639810
  %d_mul2_a64 = zext i32 %d_sum3 to i64
  %d_mul2_b64 = zext i32 %V to i64
  %d_mul2_prod = mul i64 %d_mul2_a64, %d_mul2_b64
  %d_mul2_hi = lshr i64 %d_mul2_prod, 32
  %d_mul2 = trunc i64 %d_mul2_hi to i32
  %d_sum2 = add i32 %d_mul2, 471604252
  %d_mul1_a64 = zext i32 %d_sum2 to i64
  %d_mul1_b64 = zext i32 %V to i64
  %d_mul1_prod = mul i64 %d_mul1_a64, %d_mul1_b64
  %d_mul1_hi = lshr i64 %d_mul1_prod, 32
  %d_mul1 = trunc i64 %d_mul1_hi to i32
  %d_sum1 = add i32 %d_mul1, 2021161080
  %d_mul0_a64 = zext i32 %d_sum1 to i64
  %d_mul0_b64 = zext i32 %V to i64
  %d_mul0_prod = mul i64 %d_mul0_a64, %d_mul0_b64
  %d_mul0_hi = lshr i64 %d_mul0_prod, 32
  %d_mul0 = trunc i64 %d_mul0_hi to i32
  %d_sum0 = add i32 %d_mul0, 1073741824
  %p_half_a64 = zext i32 %e_sum0 to i64
  %p_half_b64 = zext i32 %v to i64
  %p_half_prod = mul i64 %p_half_a64, %p_half_b64
  %p_half_hi = lshr i64 %p_half_prod, 32
  %p_half = trunc i64 %p_half_hi to i32
  %p = shl i32 %p_half, 1
  %lo = zext i32 %p to i64
  %hi = zext i32 %d_sum0 to i64
  %hiword = shl i64 %hi, 32
  %pair = or i64 %lo, %hiword
  ret i64 %pair
miss:
  ret i64 0
}
