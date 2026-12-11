define internal i32 @shr0(i32 %x, i32 %k) alwaysinline nounwind {
entry:
  %v0 = icmp ult i32 %k, 32
  %v1 = and i32 %k, 31
  %v2 = lshr i32 %x, %v1
  %v3 = select i1 %v0, i32 %v2, i32 0
  ret i32 %v3
}

define internal i32 @div3s(i32 %n) alwaysinline nounwind {
entry:
  %v0 = mul i32 %n, 10923
  %v1 = lshr i32 %v0, 15
  ret i32 %v1
}

define internal i32 @div15s(i32 %n) alwaysinline nounwind {
entry:
  %v0 = mul i32 %n, 2185
  %v1 = lshr i32 %v0, 15
  ret i32 %v1
}

define internal i32 @div3long(i32 %n) alwaysinline nounwind {
entry:
  %v0 = lshr i32 %n, 7
  %v1 = mul i32 %v0, 349526
  %v2 = and i32 %n, 127
  %v3 = mul i32 %v2, 349526
  %v4 = lshr i32 %v3, 7
  %v5 = add i32 %v1, %v4
  %v6 = lshr i32 %v5, 13
  ret i32 %v6
}

define internal i32 @pack_signed(i32 %anchor, i32 %rank, i32 %s) alwaysinline nounwind {
entry:
  %v0 = sub i32 0, %s
  %v1 = xor i32 %rank, %v0
  %v2 = add i32 %v1, %s
  %v3 = add i32 %anchor, %v2
  ret i32 %v3
}

define internal i32 @project(i32 %low, i32 %high, i32 %k, i32 %s, i32 %anchor) alwaysinline nounwind {
entry:
  %v0 = sub i32 %k, 1
  %v1 = shl i32 1, %v0
  %v2 = add i32 %low, %v1
  %v3 = lshr i32 %v2, %k
  %v4 = add i32 %high, %v1
  %v5 = sub i32 %v4, 1
  %v6 = lshr i32 %v5, %k
  %v7 = call i32 @pack_signed(i32 %anchor, i32 %v3, i32 %s)
  %v8 = icmp eq i32 %v3, %v6
  %v9 = select i1 %v8, i32 %v7, i32 0
  ret i32 %v9
}

define internal i32 @exp_lin(i32 %m, i32 %a, i32 %k, i32 %s) alwaysinline nounwind {
entry:
  %v0 = sub i32 25, %a
  %v1 = shl i32 1, %v0
  %v2 = icmp eq i32 %s, 0
  %v3 = sub i32 %m, %v1
  %v4 = add i32 %m, %v1
  %v5 = select i1 %v2, i32 %m, i32 %v3
  %v6 = select i1 %v2, i32 %v4, i32 %m
  %v7 = call i32 @project(i32 %v5, i32 %v6, i32 %k, i32 %s, i32 1065353216)
  ret i32 %v7
}

define internal i32 @sig_lin(i32 %m, i32 %a, i32 %k, i32 %s) alwaysinline nounwind {
entry:
  %v0 = sub i32 %k, 1
  %v1 = shl i32 1, %v0
  %v2 = sub i32 %v1, 1
  %v3 = add i32 %m, %v2
  %v4 = lshr i32 %v3, %k
  %v5 = call i32 @pack_signed(i32 1056964608, i32 %v4, i32 %s)
  ret i32 %v5
}

define internal i32 @exp_poly(i32 %m, i32 %a, i32 %k, i32 %s) alwaysinline nounwind {
entry:
  %v0 = lshr i32 %m, 8
  %v1 = mul i32 %v0, %v0
  %v2 = lshr i32 %v1, 16
  %v3 = mul i32 %v2, %v0
  %v4 = mul i32 %v2, %v2
  %v5 = add i32 %a, 8
  %v6 = lshr i32 %v1, %v5
  %v7 = shl i32 %a, 1
  %v8 = add i32 %v7, 7
  %v9 = call i32 @shr0(i32 %v3, i32 %v8)
  %v10 = call i32 @div3s(i32 %v9)
  %v11 = add i32 %v7, %a
  %v12 = add i32 %v11, 8
  %v13 = call i32 @shr0(i32 %v4, i32 %v12)
  %v14 = call i32 @div3s(i32 %v13)
  %v15 = lshr i32 512, %a
  %v16 = add i32 2, %v15
  %v17 = add i32 %v6, %v14
  %v18 = add i32 %m, %v10
  %v19 = icmp eq i32 %s, 0
  %v20 = add i32 %v18, %v17
  %v21 = sub i32 %v18, %v17
  %v22 = add i32 %v16, 2
  %v23 = sub i32 %v21, %v22
  %v24 = select i1 %v19, i32 %v20, i32 %v23
  %v25 = add i32 %v16, 5
  %v26 = add i32 %v20, %v25
  %v27 = add i32 %v21, 3
  %v28 = select i1 %v19, i32 %v26, i32 %v27
  %v29 = call i32 @project(i32 %v24, i32 %v28, i32 %k, i32 %s, i32 1065353216)
  ret i32 %v29
}

define internal i32 @sig_poly(i32 %m, i32 %a, i32 %k, i32 %s) alwaysinline nounwind {
entry:
  %v0 = lshr i32 %m, 8
  %v1 = mul i32 %v0, %v0
  %v2 = lshr i32 %v1, 16
  %v3 = mul i32 %v2, %v0
  %v4 = shl i32 %a, 1
  %v5 = add i32 %v4, 8
  %v6 = call i32 @shr0(i32 %v3, i32 %v5)
  %v7 = call i32 @div3s(i32 %v6)
  %v8 = sub i32 %m, %v7
  %v9 = sub i32 %v8, 2
  %v10 = add i32 %v8, 1
  %v11 = call i32 @project(i32 %v9, i32 %v10, i32 %k, i32 %s, i32 1056964608)
  ret i32 %v11
}

define internal i32 @tanh_pack(i32 %anchor, i32 %q) alwaysinline nounwind {
entry:
  %v0 = lshr i32 %q, 31
  %v1 = shl i32 %q, %v0
  %v2 = add i32 %v1, 2147483664
  %v3 = lshr i32 %v2, 5
  %v4 = sub i32 %v3, 67108864
  %v5 = add i32 %anchor, %v4
  ret i32 %v5
}

define internal i32 @tanh_poly(i32 %m, i32 %a, i32 %w) alwaysinline nounwind {
entry:
  %v0 = lshr i32 %m, 8
  %v1 = mul i32 %v0, %v0
  %v2 = lshr i32 %v1, 16
  %v3 = mul i32 %v2, %v0
  %v4 = shl i32 %a, 1
  %v5 = add i32 %v4, 1
  %v6 = lshr i32 %v3, %v5
  %v7 = call i32 @div3long(i32 %v6)
  %v8 = mul i32 %v2, %v2
  %v9 = lshr i32 %v8, 16
  %v10 = mul i32 %v9, %v0
  %v11 = shl i32 %a, 2
  %v12 = sub i32 %v11, 2
  %v13 = call i32 @shr0(i32 %v10, i32 %v12)
  %v14 = call i32 @div15s(i32 %v13)
  %v15 = and i32 %w, 8388607
  %v16 = shl i32 %v15, 5
  %v17 = sub i32 %v7, %v14
  %v18 = sub i32 %v16, %v17
  %v19 = sub i32 %v4, 12
  %v20 = lshr i32 11, %v19
  %v21 = add i32 3, %v20
  %v22 = and i32 %w, 4286578688
  %v23 = sub i32 %v18, %v21
  %v24 = call i32 @tanh_pack(i32 %v22, i32 %v23)
  %v25 = add i32 %v18, 2
  %v26 = call i32 @tanh_pack(i32 %v22, i32 %v25)
  %v27 = icmp eq i32 %v24, %v26
  %v28 = select i1 %v27, i32 %v24, i32 0
  ret i32 %v28
}

define dso_local i32 @wr_exp(i32 %w) nounwind {
entry:
  %v0 = shl i32 %w, 1
  %v1 = icmp uge i32 %v0, 2046820352
  br i1 %v1, label %r0, label %p0
r0:
  ret i32 0
p0:
  %v2 = lshr i32 %v0, 24
  %v3 = sub i32 127, %v2
  %v4 = lshr i32 %w, 31
  %v5 = sub i32 %v3, %v4
  %v6 = icmp uge i32 %v5, 25
  br i1 %v6, label %r1, label %p1
r1:
  ret i32 1065353216
p1:
  %v7 = and i32 %w, 8388607
  %v8 = or i32 %v7, 8388608
  %v9 = icmp uge i32 %v3, 14
  br i1 %v9, label %r2, label %p2
r2:
  %call2 = call i32 @exp_lin(i32 %v8, i32 %v3, i32 %v5, i32 %v4)
  ret i32 %call2
p2:
  %v10 = call i32 @exp_poly(i32 %v8, i32 %v3, i32 %v5, i32 %v4)
  ret i32 %v10
}

define dso_local i32 @wr_sigmoid(i32 %w) nounwind {
entry:
  %v0 = shl i32 %w, 1
  %v1 = icmp uge i32 %v0, 2046820352
  br i1 %v1, label %r0, label %p0
r0:
  ret i32 0
p0:
  %v2 = lshr i32 %v0, 24
  %v3 = sub i32 127, %v2
  %v4 = lshr i32 %w, 31
  %v5 = add i32 %v3, 1
  %v6 = sub i32 %v5, %v4
  %v7 = icmp uge i32 %v6, 25
  br i1 %v7, label %r1, label %p1
r1:
  ret i32 1056964608
p1:
  %v8 = and i32 %w, 8388607
  %v9 = or i32 %v8, 8388608
  %v10 = icmp uge i32 %v3, 12
  br i1 %v10, label %r2, label %p2
r2:
  %call2 = call i32 @sig_lin(i32 %v9, i32 %v3, i32 %v6, i32 %v4)
  ret i32 %call2
p2:
  %v11 = call i32 @sig_poly(i32 %v9, i32 %v3, i32 %v6, i32 %v4)
  ret i32 %v11
}

define dso_local i32 @wr_tanh(i32 %w) nounwind {
entry:
  %v0 = shl i32 %w, 1
  %v1 = icmp uge i32 %v0, 2046820352
  br i1 %v1, label %r0, label %p0
r0:
  ret i32 0
p0:
  %v2 = lshr i32 %v0, 24
  %v3 = sub i32 127, %v2
  %v4 = icmp uge i32 %v3, 13
  br i1 %v4, label %r1, label %p1
r1:
  ret i32 %w
p1:
  %v5 = and i32 %w, 8388607
  %v6 = or i32 %v5, 8388608
  %v7 = call i32 @tanh_poly(i32 %v6, i32 %v3, i32 %w)
  ret i32 %v7
}
