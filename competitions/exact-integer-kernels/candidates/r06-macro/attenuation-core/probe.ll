@pitch = internal unnamed_addr constant [64 x i8] [i8 0, i8 3, i8 4, i8 4, i8 5, i8 5, i8 5, i8 5, i8 6, i8 6, i8 6, i8 6, i8 6, i8 6, i8 6, i8 6, i8 7, i8 7, i8 7, i8 7, i8 7, i8 7, i8 7, i8 7, i8 7, i8 7, i8 7, i8 7, i8 7, i8 7, i8 7, i8 7, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8, i8 8], align 1

define internal i32 @att_product(i32 %z, i32 %a) alwaysinline nounwind {
entry:
  %v0 = and i32 %z, 8388607
  %v1 = or i32 %v0, 8388608
  %v2 = lshr i32 %v1, 8
  %v3 = lshr i32 %a, 16
  %v4 = and i32 %a, 65535
  %v5 = mul i32 %v2, %v3
  %v6 = and i32 %v1, 255
  %v7 = mul i32 %v6, %v3
  %v8 = lshr i32 %v7, 8
  %v9 = mul i32 %v2, %v4
  %v10 = lshr i32 %v9, 16
  %v11 = add i32 %v5, %v8
  %v12 = add i32 %v11, %v10
  ret i32 %v12
}

define internal i32 @tproj_c(i32 %v, i32 %e, i32 %sign) alwaysinline nounwind {
entry:
  %v0 = lshr i32 %v, 31
  %v1 = xor i32 %v0, 1
  %v2 = icmp eq i32 %e, 128
  %v3 = select i1 %v2, i32 2, i32 %v1
  %v4 = sub i32 8, %v3
  %v5 = shl i32 1, %v4
  %v6 = lshr i32 %v5, 1
  %v7 = add i32 %v, %v6
  %v8 = sub i32 %v5, 1
  %v9 = and i32 %v7, %v8
  %v10 = sub i32 %v5, 3
  %v11 = icmp uge i32 %v9, %v10
  br i1 %v11, label %r0, label %p0
r0:
  ret i32 0
p0:
  %v12 = lshr i32 %v7, %v4
  %v13 = sub i32 %e, %v3
  %v14 = sub i32 %v13, 1
  %v15 = shl i32 %v14, 23
  %v16 = add i32 %v15, %v12
  %v17 = or i32 %v16, %sign
  ret i32 %v17
}

define internal i32 @sig_below_c(i32 %v, i32 %e, i32 %s) alwaysinline nounwind {
entry:
  %v0 = sub i32 135, %e
  %v1 = sub i32 %v0, %s
  %v2 = shl i32 1, %v1
  %v3 = lshr i32 %v2, 1
  %v4 = add i32 %v, %v3
  %v5 = sub i32 %v2, 1
  %v6 = and i32 %v4, %v5
  %v7 = sub i32 %v2, 3
  %v8 = icmp uge i32 %v6, %v7
  br i1 %v8, label %r0, label %p0
r0:
  ret i32 0
p0:
  %v9 = lshr i32 %v4, %v1
  %v10 = sub i32 0, %s
  %v11 = xor i32 %v9, %v10
  %v12 = add i32 %v11, %s
  %v13 = add i32 1056964608, %v12
  ret i32 %v13
}

define internal i32 @sig_above_c(i32 %v, i32 %e) alwaysinline nounwind {
entry:
  %v0 = sub i32 %e, 127
  %v1 = and i32 %v0, 31
  %v2 = icmp eq i32 %e, 126
  %v3 = lshr i32 2147483648, %v1
  %v4 = select i1 %v2, i32 0, i32 %v3
  %v5 = sub i32 %v4, %v
  %v6 = lshr i32 %v5, 26
  %v7 = icmp eq i32 %v6, 0
  br i1 %v7, label %r0, label %p0
r0:
  ret i32 0
p0:
  %v8_p = getelementptr inbounds [64 x i8], ptr @pitch, i32 0, i32 %v6
  %v8_b = load i8, ptr %v8_p, align 1
  %v8 = zext i8 %v8_b to i32
  %v9 = add i32 %v8, 23
  %v10 = shl i32 1, %v9
  %v11 = sub i32 %v5, %v10
  %v12 = icmp ult i32 %v11, 4
  br i1 %v12, label %r1, label %p1
r1:
  ret i32 0
p1:
  %v13 = sub i32 %v5, 4
  %v14 = shl i32 1, %v8
  %v15 = lshr i32 %v14, 1
  %v16 = add i32 %v13, %v15
  %v17 = sub i32 %v14, 1
  %v18 = and i32 %v16, %v17
  %v19 = sub i32 %v14, 3
  %v20 = icmp uge i32 %v18, %v19
  br i1 %v20, label %r2, label %p2
r2:
  ret i32 0
p2:
  %v21 = lshr i32 %v16, %v8
  %v22 = add i32 %e, %v8
  %v23 = sub i32 %v22, 10
  %v24 = shl i32 %v23, 23
  %v25 = add i32 %v24, %v21
  ret i32 %v25
}

define internal i32 @tproj_v(i32 %v, i32 %e, i32 %sign) alwaysinline nounwind {
entry:
  %v0 = lshr i32 %v, 31
  %v1 = xor i32 %v0, 1
  %v2 = icmp eq i32 %e, 128
  %v3 = select i1 %v2, i32 2, i32 %v1
  %v4 = sub i32 8, %v3
  %v5 = shl i32 1, %v4
  %v6 = lshr i32 %v5, 1
  %v7 = add i32 %v, %v6
  %v8 = sub i32 %v5, 1
  %v9 = and i32 %v7, %v8
  %v10 = sub i32 %v5, 1
  %v11 = icmp uge i32 %v9, %v10
  br i1 %v11, label %r0, label %p0
r0:
  ret i32 0
p0:
  %v12 = lshr i32 %v7, %v4
  %v13 = sub i32 %e, %v3
  %v14 = sub i32 %v13, 1
  %v15 = shl i32 %v14, 23
  %v16 = add i32 %v15, %v12
  %v17 = or i32 %v16, %sign
  ret i32 %v17
}

define internal i32 @sig_below_v(i32 %v, i32 %e, i32 %s) alwaysinline nounwind {
entry:
  %v0 = sub i32 135, %e
  %v1 = sub i32 %v0, %s
  %v2 = shl i32 1, %v1
  %v3 = lshr i32 %v2, 1
  %v4 = add i32 %v, %v3
  %v5 = sub i32 %v2, 1
  %v6 = and i32 %v4, %v5
  %v7 = sub i32 %v2, 1
  %v8 = icmp uge i32 %v6, %v7
  br i1 %v8, label %r0, label %p0
r0:
  ret i32 0
p0:
  %v9 = lshr i32 %v4, %v1
  %v10 = sub i32 0, %s
  %v11 = xor i32 %v9, %v10
  %v12 = add i32 %v11, %s
  %v13 = add i32 1056964608, %v12
  ret i32 %v13
}

define internal i32 @sig_above_v(i32 %v, i32 %e) alwaysinline nounwind {
entry:
  %v0 = sub i32 %e, 127
  %v1 = and i32 %v0, 31
  %v2 = icmp eq i32 %e, 126
  %v3 = lshr i32 2147483648, %v1
  %v4 = select i1 %v2, i32 0, i32 %v3
  %v5 = sub i32 %v4, %v
  %v6 = lshr i32 %v5, 26
  %v7 = icmp eq i32 %v6, 0
  br i1 %v7, label %r0, label %p0
r0:
  ret i32 0
p0:
  %v8_p = getelementptr inbounds [64 x i8], ptr @pitch, i32 0, i32 %v6
  %v8_b = load i8, ptr %v8_p, align 1
  %v8 = zext i8 %v8_b to i32
  %v9 = add i32 %v8, 23
  %v10 = shl i32 1, %v9
  %v11 = sub i32 %v5, %v10
  %v12 = icmp ult i32 %v11, 2
  br i1 %v12, label %r1, label %p1
r1:
  ret i32 0
p1:
  %v13 = sub i32 %v5, 2
  %v14 = shl i32 1, %v8
  %v15 = lshr i32 %v14, 1
  %v16 = add i32 %v13, %v15
  %v17 = sub i32 %v14, 1
  %v18 = and i32 %v16, %v17
  %v19 = sub i32 %v14, 1
  %v20 = icmp uge i32 %v18, %v19
  br i1 %v20, label %r2, label %p2
r2:
  ret i32 0
p2:
  %v21 = lshr i32 %v16, %v8
  %v22 = add i32 %e, %v8
  %v23 = sub i32 %v22, 10
  %v24 = shl i32 %v23, 23
  %v25 = add i32 %v24, %v21
  ret i32 %v25
}

define dso_local i32 @ac_tanh(i32 %w, i32 %given) nounwind {
entry:
  %v0 = and i32 %w, 2147483647
  %v1 = sub i32 %v0, 1023410176
  %v2 = icmp uge i32 %v1, 58720256
  br i1 %v2, label %r0, label %p0
r0:
  ret i32 0
p0:
  %v3 = lshr i32 %v0, 23
  %v4 = call i32 @att_product(i32 %v0, i32 %given)
  %v5 = and i32 %w, 2147483648
  %v6 = call i32 @tproj_c(i32 %v4, i32 %v3, i32 %v5)
  ret i32 %v6
}

define dso_local i32 @ac_sigmoid(i32 %w, i32 %given) nounwind {
entry:
  %v0 = and i32 %w, 2147483647
  %v1 = sub i32 %v0, 1023410176
  %v2 = icmp uge i32 %v1, 67108864
  br i1 %v2, label %r0, label %p0
r0:
  ret i32 0
p0:
  %v3 = sub i32 %v0, 8388608
  %v4 = lshr i32 %v3, 23
  %v5 = call i32 @att_product(i32 %v3, i32 %given)
  %v6 = lshr i32 %w, 31
  %v7 = icmp uge i32 %v4, 126
  %v8 = select i1 %v7, i32 1, i32 0
  %v9 = and i32 %v6, %v8
  %v10 = icmp eq i32 %v9, 1
  br i1 %v10, label %r1, label %p1
r1:
  %call1 = call i32 @sig_above_c(i32 %v5, i32 %v4)
  ret i32 %call1
p1:
  %v11 = call i32 @sig_below_c(i32 %v5, i32 %v4, i32 %v6)
  ret i32 %v11
}

define dso_local i32 @av_tanh(i32 %w, i32 %given) nounwind {
entry:
  %v0 = and i32 %w, 2147483647
  %v1 = sub i32 %v0, 1023410176
  %v2 = icmp uge i32 %v1, 58720256
  br i1 %v2, label %r0, label %p0
r0:
  ret i32 0
p0:
  %v3 = lshr i32 %v0, 23
  %v4 = and i32 %w, 2147483648
  %v5 = call i32 @tproj_v(i32 %given, i32 %v3, i32 %v4)
  ret i32 %v5
}

define dso_local i32 @av_sigmoid(i32 %w, i32 %given) nounwind {
entry:
  %v0 = and i32 %w, 2147483647
  %v1 = sub i32 %v0, 1023410176
  %v2 = icmp uge i32 %v1, 67108864
  br i1 %v2, label %r0, label %p0
r0:
  ret i32 0
p0:
  %v3 = sub i32 %v0, 8388608
  %v4 = lshr i32 %v3, 23
  %v5 = lshr i32 %w, 31
  %v6 = icmp uge i32 %v4, 126
  %v7 = select i1 %v6, i32 1, i32 0
  %v8 = and i32 %v5, %v7
  %v9 = icmp eq i32 %v8, 1
  br i1 %v9, label %r1, label %p1
r1:
  %call1 = call i32 @sig_above_v(i32 %given, i32 %v4)
  ret i32 %call1
p1:
  %v10 = call i32 @sig_below_v(i32 %given, i32 %v4, i32 %v5)
  ret i32 %v10
}
