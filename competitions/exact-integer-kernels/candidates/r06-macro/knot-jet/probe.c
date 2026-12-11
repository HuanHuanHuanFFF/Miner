/* Diagnostic integer C11: zero is a decline, not a result. */
static const uint32_t bank[513] = {
    0x22fe1082u, 0x2357647au, 0x23b38e59u, 0x2412a52cu, 0x2474c0b9u, 0x24d9f986u, 0x254268e2u, 0x25ae28ebu,
    0x261d5490u, 0x2690079du, 0x27065ebfu, 0x2780778du, 0x27fe708eu, 0x284034a0u, 0x28834111u, 0x28c86e5eu,
    0x290fcdd2u, 0x29597146u, 0x29a56b22u, 0x29f3ce66u, 0x2a44aeabu, 0x2a982029u, 0x2aee37beu, 0x2b470aefu,
    0x2ba2aff2u, 0x2c013db0u, 0x2c62cbcdu, 0x2cc772afu, 0x2d2f4b7du, 0x2d9a7031u, 0x2e08fb92u, 0x2e7b0945u,
    0x2ef0b5ceu, 0x2f6a1e98u, 0x2fe761feu, 0x30344fa9u, 0x3076fb72u, 0x30bbc505u, 0x3102bd95u, 0x314bf6e0u,
    0x31978336u, 0x31e57579u, 0x3235e126u, 0x3288da5au, 0x32de75d2u, 0x3336c8f6u, 0x3391e9dbu, 0x33efef4au,
    0x3450f0c5u, 0x34b5068du, 0x351c49a7u, 0x3586d3e5u, 0x35f4bfeau, 0x36662931u, 0x36db2c16u, 0x3753e5dau,
    0x37d074acu, 0x38287bd8u, 0x386ac784u, 0x38af2dedu, 0x38f5c02du, 0x393e8fe9u, 0x3989af55u, 0x39d7313au,
    0x3a2728f9u, 0x3a79aa8fu, 0x3aceca9du, 0x3b269e6du, 0x3b813bf3u, 0x3bdeb9d8u, 0x3c3f2f7bu, 0x3ca2b4fau,
    0x3d096337u, 0x3d7353deu, 0x3de0a16cu, 0x3e516736u, 0x3ec5c16cu, 0x3f3dcd26u, 0x3fb9a867u, 0x401cb914u,
    0x405ea52du, 0x40a2a8fbu, 0x40e8d57fu, 0x41313c44u, 0x417bef64u, 0x41c9018du, 0x42188603u, 0x426a90a8u,
    0x42bf35ffu, 0x43168b32u, 0x4370a617u, 0x43cd9d34u, 0x442d87c9u, 0x44907dcfu, 0x44f69806u, 0x455feff4u,
    0x45cc9ff0u, 0x463cc326u, 0x46b075a0u, 0x4727d44bu, 0x47a2fd00u, 0x48110744u, 0x48529455u, 0x48963616u,
    0x48dbfd70u, 0x4923fbd5u, 0x496e4345u, 0x49bae653u, 0x4a09f827u, 0x4a5b8c87u, 0x4aafb7d7u, 0x4b068f24u,
    0x4b602823u, 0x4bbc993cu, 0x4c1bf98au, 0x4c7e60e7u, 0x4ce3e7edu, 0x4d4ca7feu, 0x4db8bb4bu, 0x4e283cd9u,
    0x4e9b4889u, 0x4f11fb1eu, 0x4f8c7247u, 0x50056650u, 0x504694e1u, 0x5089d523u, 0x50cf37e5u, 0x5116ce81u,
    0x5160aadcu, 0x51acdf6fu, 0x51fb7f46u, 0x524c9e0bu, 0x52a05005u, 0x52f6aa21u, 0x534fc1f6u, 0x53abadcbu,
    0x540a849bu, 0x546c5e1cu, 0x54d152c5u, 0x55397bd4u, 0x55a4f353u, 0x5613d422u, 0x568639f8u, 0x56fc4170u,
    0x5776080cu, 0x57f3ac40u, 0x583aa6bau, 0x587d8608u, 0x58c284c3u, 0x5909b42bu, 0x5953260cu, 0x599eecc3u,
    0x59ed1b43u, 0x5a3dc516u, 0x5a90fe68u, 0x5ae6dc08u, 0x5b3f736du, 0x5b9adabeu, 0x5bf928d6u, 0x5c5a7547u,
    0x5cbed866u, 0x5d266b4du, 0x5d9147e0u, 0x5dff88d6u, 0x5e7149c2u, 0x5ee6a714u, 0x5f5fbe23u, 0x5fdcad36u,
    0x602ec9c5u, 0x607148acu, 0x60b5e3f0u, 0x60fcacb9u, 0x6145b4bau, 0x61910e34u, 0x61decbfeu, 0x622f0188u,
    0x6281c2e0u, 0x62d724b7u, 0x632f3c66u, 0x638a1ff3u, 0x63e7e617u, 0x6448a644u, 0x64ac78abu, 0x65137642u,
    0x657db8c7u, 0x65eb5acdu, 0x665c77bcu, 0x66d12bdcu, 0x6749945au, 0x67c5cf53u, 0x6822fdeau, 0x68651cf5u,
    0x68a95552u, 0x68efb810u, 0x693856c8u, 0x698343a2u, 0x69d0915au, 0x6a205343u, 0x6a729d4eu, 0x6ac7840fu,
    0x6b1f1cbfu, 0x6b797d45u, 0x6bd6bc3au, 0x6c36f0edu, 0x6c9a336du, 0x6d009c8bu, 0x6d6a45e1u, 0x6dd749dbu,
    0x6e47c3b9u, 0x6ebbcf9cu, 0x6f338a86u, 0x6faf1266u, 0x70174310u, 0x705902c9u, 0x709cd8ceu, 0x70e2d614u,
    0x712b0c1cu, 0x71758cf2u, 0x71c26b39u, 0x7211ba28u, 0x72638d92u, 0x72b7f9eeu, 0x730f1457u, 0x7368f293u,
    0x73c5ab1bu, 0x7425551eu, 0x74880886u, 0x74edde01u, 0x7556ef05u, 0x75c355d6u, 0x76332d8fu, 0x76a69226u,
    0x771da076u, 0x77987642u, 0x780b9920u, 0x784cfa10u, 0x78906e4au, 0x78d606aau, 0x791dd498u, 0x7967ea08u,
    0x79b4597eu, 0x7a033618u, 0x7a54938du, 0x7aa88634u, 0x7aff230bu, 0x7b587fb9u, 0x7bb4b297u, 0x7c13d2b1u,
    0x7c75f7cfu, 0x7cdb3a7cu, 0x7d43b409u, 0x7daf7e95u, 0x7e1eb512u, 0x7e917350u, 0x7f07d5feu, 0x7f81fab5u,
    0x80000000u, 0x804102b0u, 0x808415acu, 0x80c949b8u, 0x8110b023u, 0x815a5ac6u, 0x81a65c0cu, 0x81f4c6f5u,
    0x8245af1eu, 0x829928c0u, 0x82ef48bbu, 0x83482496u, 0x83a3d28au, 0x84026982u, 0x84640124u, 0x84c8b1d7u,
    0x853094c7u, 0x859bc3eeu, 0x860a5a19u, 0x867c72ecu, 0x86f22af0u, 0x876b9f92u, 0x87e8ef31u, 0x88351c90u,
    0x8877cedau, 0x88bc9f23u, 0x89039ea0u, 0x894cdf10u, 0x899872c4u, 0x89e66ca2u, 0x8a36e028u, 0x8a89e173u,
    0x8adf8546u, 0x8b37e108u, 0x8b930ad1u, 0x8bf1196cu, 0x8c52245eu, 0x8cb643e9u, 0x8d1d9116u, 0x8d8825b9u,
    0x8df61c77u, 0x8e6790cfu, 0x8edc9f1eu, 0x8f5564a9u, 0x8fd1ffa2u, 0x90294798u, 0x906b99bbu, 0x90b006d1u,
    0x90f69ff3u, 0x913f76cau, 0x918a9d8au, 0x91d826ffu, 0x9228268au, 0x927ab02du, 0x92cfd88au, 0x9327b4ebu,
    0x93825b48u, 0x93dfe24cu, 0x94406158u, 0x94a3f08cu, 0x950aa8ceu, 0x9574a3cbu, 0x95e1fc03u, 0x9652cccdu,
    0x96c7325cu, 0x973f49cdu, 0x97bb3124u, 0x981d83aeu, 0x985f7636u, 0x98a380a6u, 0x98e9b403u, 0x993221d8u,
    0x997cdc41u, 0x99c9f5efu, 0x9a198227u, 0x9a6b94cdu, 0x9ac04266u, 0x9b17a01fu, 0x9b71c3ceu, 0x9bcec3fdu,
    0x9c2eb7edu, 0x9c91b79bu, 0x9cf7dbc8u, 0x9d613dfdu, 0x9dcdf893u, 0x9e3e26bau, 0x9eb1e47du, 0x9f294eceu,
    0x9fa48386u, 0xa011d0bau, 0xa0536430u, 0xa0970c8au, 0xa0dcdab3u, 0xa124e01eu, 0xa16f2ecdu, 0xa1bbd955u,
    0xa20af2e0u, 0xa25c8f35u, 0xa2b0c2bbu, 0xa307a281u, 0xa361443eu, 0xa3bdbe5bu, 0xa41d27f8u, 0xa47f98eeu,
    0xa4e529dcu, 0xa54df425u, 0xa5ba11fdu, 0xa6299e6cu, 0xa69cb555u, 0xa713737fu, 0xa78df69au, 0xa8062ea4u,
    0xa8476391u, 0xa88aaa62u, 0xa8d013e9u, 0xa917b180u, 0xa9619510u, 0xa9add112u, 0xa9fc7896u, 0xaa4d9f44u,
    0xaaa15968u, 0xaaf7bbf1u, 0xab50dc77u, 0xabacd144u, 0xac0bb154u, 0xac6d9461u, 0xacd292e3u, 0xad3ac61cu,
    0xada64817u, 0xae1533b7u, 0xae87a4b6u, 0xaefdb7b2u, 0xaf778a30u, 0xaff53aa5u, 0xb03b743fu, 0xb07e5a13u,
    0xb0c35f8au, 0xb10a95e4u, 0xb1540eefu, 0xb19fdd0bu, 0xb1ee132au, 0xb23ec4dcu, 0xb292064du, 0xb2e7ec4du,
    0xb3408c57u, 0xb39bfc93u, 0xb3fa53deu, 0xb45ba9cdu, 0xb4c016b8u, 0xb527b3b9u, 0xb5929ab8u, 0xb600e671u,
    0xb672b275u, 0xb6e81b3au, 0xb7613e19u, 0xb7de395du, 0xb82f9622u, 0xb8721b86u, 0xb8b6bd7bu, 0xb8fd8d2cu,
    0xb9469c4du, 0xb991fd20u, 0xb9dfc280u, 0xba2fffdeu, 0xba82c949u, 0xbad83374u, 0xbb3053bbu, 0xbb8b4025u,
    0xbbe90f70u, 0xbc49d90du, 0xbcadb532u, 0xbd14bcd4u, 0xbd7f09b8u, 0xbdecb66fu, 0xbe5dde67u, 0xbed29deau,
    0xbf4b1228u, 0xbfc7593eu, 0xc023c920u, 0xc065ee9eu, 0xc0aa2da4u, 0xc0f09740u, 0xc1393d0du, 0xc1843137u,
    0xc1d18679u, 0xc221502au, 0xc273a23cu, 0xc2c89146u, 0xc3203281u, 0xc37a9bd9u, 0xc3d7e3e6u, 0xc43821fcu,
    0xc49b6e2bu, 0xc501e147u, 0xc56b94ecu, 0xc5d8a388u, 0xc649285fu, 0xc6bd3f94u, 0xc735062cu, 0xc7b09a1au,
    0xc8180d22u, 0xc859d345u, 0xc89dafe7u, 0xc8e3b402u, 0xc92bf115u, 0xc9767930u, 0xc9c35ef7u, 0xca12b5a2u,
    0xca649108u, 0xcab905a0u, 0xcb102888u, 0xcb6a0f89u, 0xcbc6d11du, 0xcc268475u, 0xcc89417eu, 0xccef20e8u,
    0xcd583c2cu, 0xcdc4ad91u, 0xce349033u, 0xcea8000du, 0xcf1f19f9u, 0xcf99fbc1u, 0xd00c620eu, 0xd04dc95fu,
    0xd091442du, 0xd0d6e358u, 0xd11eb848u, 0xd168d4f1u, 0xd1b54bddu, 0xd2043028u, 0xd255958du, 0xd2a99064u,
    0xd30035afu, 0xd3599b15u, 0xd3b5d6f1u, 0xd4150053u, 0xd4772f04u, 0xd4dc7b93u, 0xd544ff51u, 0xd5b0d460u,
    0xd62015b7u, 0xd692df27u, 0xd7094d61u, 0xd7837e03u, 0xd800c7cdu, 0xd841d0d4u, 0xd884ea5bu, 0xd8ca2528u,
    0xd911928au, 0xd95b445cu, 0xd9a74d0cu, 0xd9f5bf9du, 0xda46afaau, 0xda9a3171u, 0xdaf059d3u, 0xdb493e59u,
    0xdba4f53fu,
};

uint32_t kj_exp(uint32_t w)
{
    uint32_t v0 = w & 2147483647u;
    uint32_t v1 = v0 - 1023410176u;
    uint32_t v2 = v1 < 67108864u;
    if (!v2) return 0u;
    uint32_t v3 = v0 & 8388607u;
    uint32_t v4 = v3 | 8388608u;
    uint32_t v5 = v0 >> 23u;
    uint32_t v6 = v5 - 122u;
    uint32_t v7 = v4 << v6;
    uint32_t v8 = w >> 31u;
    uint32_t v9 = 0u - v8;
    uint32_t v10 = v7 ^ v9;
    uint32_t v11 = v10 - v9;
    uint32_t v12 = v11 + 2147483648u;
    uint32_t v13 = v12 >> 23u;
    uint32_t v14 = bank[v13];
    uint32_t v15 = v13 + 1u;
    uint32_t v16 = bank[v15];
    uint32_t v17 = v14 >> 27u;
    uint32_t v18 = v14 ^ v16;
    uint32_t v19 = v18 < 134217728u;
    if (!v19) return 0u;
    uint32_t v20 = v12 & 8388607u;
    uint32_t v21 = v20 + 32u;
    uint32_t v22 = v21 >> 6u;
    uint32_t v23 = v22 - 65536u;
    uint32_t v24 = v23 * v23;
    uint32_t v25 = v22 - 1u;
    uint32_t v26 = v25 < 131071u;
    uint32_t v27 = v24 ^ 4294967295u;
    uint32_t v28 = v27 >> 15u;
    uint32_t v29 = 0u - v26;
    uint32_t v30 = v28 & v29;
    uint32_t v31 = v30 >> 6u;
    uint32_t v32 = (((v23 ^ 0x80000000u) >> 5u) - (0x80000000u >> 5u));
    uint32_t v33 = v31 * v32;
    uint32_t v34 = v33 * 683u;
    uint32_t v35 = (((v34 ^ 0x80000000u) >> 22u) - (0x80000000u >> 22u));
    uint32_t v36 = v20 << 2u;
    uint32_t v37 = v30 + v35;
    uint32_t v38 = v36 - v37;
    uint32_t v39 = v16 - v14;
    uint32_t v40 = v39 >> 13u;
    uint32_t v41 = v39 & 8191u;
    uint32_t v42 = v38 >> 12u;
    uint32_t v43 = v38 & 4095u;
    uint32_t v44 = v40 * v43;
    uint32_t v45 = v44 << 1u;
    uint32_t v46 = v41 * v42;
    uint32_t v47 = v45 + v46;
    uint32_t v48 = v40 * v42;
    uint32_t v49 = v41 * v43;
    uint32_t v50 = v49 >> 12u;
    uint32_t v51 = v47 + v50;
    uint32_t v52 = v51 >> 13u;
    uint32_t v53 = v48 + v52;
    uint32_t v54 = v14 & 134217727u;
    uint32_t v55 = v54 + v53;
    uint32_t v56 = v55 + 8u;
    uint32_t v57 = v56 - 4u;
    uint32_t v58 = v57 & 15u;
    uint32_t v59 = v58 < 8u;
    if (!v59) return 0u;
    uint32_t v60 = v17 + 111u;
    uint32_t v61 = v60 << 23u;
    uint32_t v62 = v56 >> 4u;
    uint32_t v63 = v61 + v62;
    return v63;
}

uint32_t kj_gift(uint32_t w, uint32_t weight)
{
    uint32_t v0 = w & 2147483647u;
    uint32_t v1 = v0 - 1023410176u;
    uint32_t v2 = v1 < 67108864u;
    if (!v2) return 0u;
    uint32_t v3 = v0 & 8388607u;
    uint32_t v4 = v3 | 8388608u;
    uint32_t v5 = v0 >> 23u;
    uint32_t v6 = v5 - 122u;
    uint32_t v7 = v4 << v6;
    uint32_t v8 = w >> 31u;
    uint32_t v9 = 0u - v8;
    uint32_t v10 = v7 ^ v9;
    uint32_t v11 = v10 - v9;
    uint32_t v12 = v11 + 2147483648u;
    uint32_t v13 = v12 >> 23u;
    uint32_t v14 = bank[v13];
    uint32_t v15 = v13 + 1u;
    uint32_t v16 = bank[v15];
    uint32_t v17 = v14 >> 27u;
    uint32_t v18 = v14 ^ v16;
    uint32_t v19 = v18 < 134217728u;
    if (!v19) return 0u;
    uint32_t v20 = v16 - v14;
    uint32_t v21 = v20 >> 13u;
    uint32_t v22 = v20 & 8191u;
    uint32_t v23 = weight >> 12u;
    uint32_t v24 = weight & 4095u;
    uint32_t v25 = v21 * v24;
    uint32_t v26 = v25 << 1u;
    uint32_t v27 = v22 * v23;
    uint32_t v28 = v26 + v27;
    uint32_t v29 = v21 * v23;
    uint32_t v30 = v22 * v24;
    uint32_t v31 = v30 >> 12u;
    uint32_t v32 = v28 + v31;
    uint32_t v33 = v32 >> 13u;
    uint32_t v34 = v29 + v33;
    uint32_t v35 = v14 & 134217727u;
    uint32_t v36 = v35 + v34;
    uint32_t v37 = v36 + 8u;
    uint32_t v38 = v37 - 4u;
    uint32_t v39 = v38 & 15u;
    uint32_t v40 = v39 < 8u;
    if (!v40) return 0u;
    uint32_t v41 = v17 + 111u;
    uint32_t v42 = v41 << 23u;
    uint32_t v43 = v37 >> 4u;
    uint32_t v44 = v42 + v43;
    return v44;
}

uint32_t kj_unchecked(uint32_t w)
{
    uint32_t v0 = w & 2147483647u;
    uint32_t v1 = v0 - 1023410176u;
    uint32_t v2 = v1 < 67108864u;
    if (!v2) return 0u;
    uint32_t v3 = v0 & 8388607u;
    uint32_t v4 = v3 | 8388608u;
    uint32_t v5 = v0 >> 23u;
    uint32_t v6 = v5 - 122u;
    uint32_t v7 = v4 << v6;
    uint32_t v8 = w >> 31u;
    uint32_t v9 = 0u - v8;
    uint32_t v10 = v7 ^ v9;
    uint32_t v11 = v10 - v9;
    uint32_t v12 = v11 + 2147483648u;
    uint32_t v13 = v12 >> 23u;
    uint32_t v14 = bank[v13];
    uint32_t v15 = v13 + 1u;
    uint32_t v16 = bank[v15];
    uint32_t v17 = v14 >> 27u;
    uint32_t v18 = v14 ^ v16;
    uint32_t v19 = v18 < 134217728u;
    if (!v19) return 0u;
    uint32_t v20 = v12 & 8388607u;
    uint32_t v21 = v20 + 32u;
    uint32_t v22 = v21 >> 6u;
    uint32_t v23 = v22 - 65536u;
    uint32_t v24 = v23 * v23;
    uint32_t v25 = v22 - 1u;
    uint32_t v26 = v25 < 131071u;
    uint32_t v27 = v24 ^ 4294967295u;
    uint32_t v28 = v27 >> 15u;
    uint32_t v29 = 0u - v26;
    uint32_t v30 = v28 & v29;
    uint32_t v31 = v30 >> 6u;
    uint32_t v32 = (((v23 ^ 0x80000000u) >> 5u) - (0x80000000u >> 5u));
    uint32_t v33 = v31 * v32;
    uint32_t v34 = v33 * 683u;
    uint32_t v35 = (((v34 ^ 0x80000000u) >> 22u) - (0x80000000u >> 22u));
    uint32_t v36 = v20 << 2u;
    uint32_t v37 = v30 + v35;
    uint32_t v38 = v36 - v37;
    uint32_t v39 = v16 - v14;
    uint32_t v40 = v39 >> 13u;
    uint32_t v41 = v39 & 8191u;
    uint32_t v42 = v38 >> 12u;
    uint32_t v43 = v38 & 4095u;
    uint32_t v44 = v40 * v43;
    uint32_t v45 = v44 << 1u;
    uint32_t v46 = v41 * v42;
    uint32_t v47 = v45 + v46;
    uint32_t v48 = v40 * v42;
    uint32_t v49 = v41 * v43;
    uint32_t v50 = v49 >> 12u;
    uint32_t v51 = v47 + v50;
    uint32_t v52 = v51 >> 13u;
    uint32_t v53 = v48 + v52;
    uint32_t v54 = v14 & 134217727u;
    uint32_t v55 = v54 + v53;
    uint32_t v56 = v55 + 8u;
    uint32_t v57 = v17 + 111u;
    uint32_t v58 = v57 << 23u;
    uint32_t v59 = v56 >> 4u;
    uint32_t v60 = v58 + v59;
    return v60;
}
