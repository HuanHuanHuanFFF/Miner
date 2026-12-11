static const uint32_t rows[40][5] = {
    {1058176674u, 917535u, 4294965405u, 174092u, 4294966946u},
    {1058177676u, 917535u, 8021u, 173413u, 4294967044u},
    {1058178679u, 983071u, 1930u, 345626u, 4294966808u},
    {1058179682u, 983071u, 4294953909u, 344512u, 4294966782u},
    {1061361415u, 983133u, 4294961227u, 4294794890u, 4294942263u},
    {1061364385u, 917597u, 4294963844u, 4294856136u, 4294954835u},
    {1061367353u, 917597u, 3989u, 4294831181u, 4294954850u},
    {1061370320u, 983133u, 5721u, 4294645425u, 4294942216u},
    {1054540476u, 1048639u, 4294952280u, 4294262323u, 4294965022u},
    {1054538471u, 1114175u, 4294964541u, 4293548126u, 4294962670u},
    {1054536466u, 983103u, 3799u, 4294610265u, 4294966013u},
    {1054534461u, 983103u, 5973u, 4294607894u, 4294966121u},
    {1047765989u, 983411u, 8609u, 358425u, 4294867646u},
    {1047754109u, 983411u, 5257u, 159065u, 4294867673u},
    {1047742235u, 852339u, 4294967085u, 4294957227u, 4294942378u},
    {1047730367u, 1048947u, 4294947899u, 4294488028u, 4294767929u},
    {1049685622u, 1048811u, 29009u, 1021702u, 4294933140u},
    {1049693158u, 917739u, 4294959291u, 238305u, 4294958816u},
    {1049700692u, 983275u, 4294952096u, 442720u, 4294950047u},
    {1049708225u, 917739u, 4294959445u, 204175u, 4294958758u},
    {1062372902u, 1048742u, 4294937124u, 4294436914u, 4294688374u},
    {1062378201u, 983205u, 6266u, 504480u, 4294827962u},
    {1062383492u, 917669u, 5484u, 112919u, 4294897729u},
    {1062388775u, 983205u, 4294966651u, 4294914907u, 4294828250u},
    {1068186766u, 917590u, 605u, 4294767135u, 5494u},
    {1068189506u, 1048662u, 10146u, 4294210698u, 21841u},
    {1068192247u, 983126u, 4294965452u, 4294610834u, 10994u},
    {1068194988u, 983126u, 13067u, 4294632949u, 10886u},
    {1078787231u, 983450u, 4294963301u, 4294939593u, 209997u},
    {1078800356u, 917914u, 7232u, 196166u, 105086u},
    {1078813495u, 1114523u, 4294944859u, 4294023875u, 841651u},
    {1078826646u, 1048987u, 3444u, 370074u, 421115u},
    {1061117036u, 983136u, 4294966056u, 4294632219u, 4294955101u},
    {1061113975u, 917600u, 5965u, 4294787596u, 4294961112u},
    {1061110914u, 983136u, 662u, 4294583260u, 4294955091u},
    {1061107854u, 917600u, 4294966097u, 4294763141u, 4294961106u},
    {1050663597u, 983360u, 13376u, 4294661504u, 4294803670u},
    {1050653371u, 983359u, 2687u, 415720u, 4294803676u},
    {1050643155u, 917823u, 4294963640u, 44292u, 4294885684u},
    {1050632950u, 983359u, 16315u, 4294729454u, 4294804093u},
};

uint32_t rp_sigmoid(uint32_t w) {
    uint32_t m=w & 2147483647u;
    uint32_t raw_e=m >> 23u;
    uint32_t rel_e=raw_e - 125u;
    uint32_t too_e=rel_e >= 3u;
    if (too_e) return 0u;
    uint32_t wrong_e=rel_e & 1u;
    uint32_t hole=wrong_e != 0u;
    if (hole) return 0u;
    uint32_t man=m & 8388607u;
    uint32_t off=man - 1376256u;
    uint32_t too_off=off >= 32768u;
    if (too_off) return 0u;
    uint32_t eb=rel_e << 1u;
    uint32_t tb=off >> 13u;
    uint32_t ix=eb + tb;
    uint32_t res=off & 8191u;
    uint32_t sign=w >> 31u;
    uint32_t shift=sign * 8u;
    uint32_t ix2=ix + shift;
    uint32_t j=ix2 + 0u;
    uint32_t y=rows[j][0u];
    uint32_t meta=rows[j][1u];
    uint32_t q=meta >> 16u;
    uint32_t g=meta & 65535u;
    uint32_t G=g * res;
    uint32_t Ai=rows[j][2u];
    uint32_t Bi=rows[j][3u];
    uint32_t Ci=rows[j][4u];
    uint32_t curvh = ((Ci^2147483648u)>>13u)-(2147483648u>>13u);
    uint32_t curvl=Ci & 8191u;
    uint32_t curvp=curvh * res;
    uint32_t curvo=curvl * res;
    uint32_t curvq=curvo >> 13u;
    uint32_t curv=curvp + curvq;
    uint32_t Beff=Bi + curv;
    uint32_t delh = ((Beff^2147483648u)>>13u)-(2147483648u>>13u);
    uint32_t dell=Beff & 8191u;
    uint32_t delp=delh * res;
    uint32_t delo=dell * res;
    uint32_t delq=delo >> 13u;
    uint32_t del=delp + delq;
    uint32_t z=Ai + del;
    uint32_t ph0=G & 255u;
    uint32_t phq=q - 8u;
    uint32_t ph=ph0 << phq;
    uint32_t midq=q - 1u;
    uint32_t bias=1u << midq;
    uint32_t bias2=bias + ph;
    uint32_t r0=z + bias2;
    uint32_t res_word = ((r0^2147483648u)>>q)-(2147483648u>>q);
    uint32_t h=G >> 8u;
    uint32_t gain=res_word + h;
    uint32_t sm=0u - sign;
    uint32_t fl=gain ^ sm;
    uint32_t ga=fl - sm;
    uint32_t answer=y + ga;
    return answer;
}

uint32_t rp_tanh(uint32_t w) {
    uint32_t m=w & 2147483647u;
    uint32_t raw_e=m >> 23u;
    uint32_t rel_e=raw_e - 125u;
    uint32_t too_e=rel_e >= 3u;
    if (too_e) return 0u;
    uint32_t wrong_e=rel_e & 1u;
    uint32_t hole=wrong_e != 0u;
    if (hole) return 0u;
    uint32_t man=m & 8388607u;
    uint32_t off=man - 1376256u;
    uint32_t too_off=off >= 32768u;
    if (too_off) return 0u;
    uint32_t eb=rel_e << 1u;
    uint32_t tb=off >> 13u;
    uint32_t ix=eb + tb;
    uint32_t res=off & 8191u;
    uint32_t j=ix + 16u;
    uint32_t y=rows[j][0u];
    uint32_t meta=rows[j][1u];
    uint32_t q=meta >> 16u;
    uint32_t g=meta & 65535u;
    uint32_t G=g * res;
    uint32_t Ai=rows[j][2u];
    uint32_t Bi=rows[j][3u];
    uint32_t Ci=rows[j][4u];
    uint32_t curvh = ((Ci^2147483648u)>>13u)-(2147483648u>>13u);
    uint32_t curvl=Ci & 8191u;
    uint32_t curvp=curvh * res;
    uint32_t curvo=curvl * res;
    uint32_t curvq=curvo >> 13u;
    uint32_t curv=curvp + curvq;
    uint32_t Beff=Bi + curv;
    uint32_t delh = ((Beff^2147483648u)>>13u)-(2147483648u>>13u);
    uint32_t dell=Beff & 8191u;
    uint32_t delp=delh * res;
    uint32_t delo=dell * res;
    uint32_t delq=delo >> 13u;
    uint32_t del=delp + delq;
    uint32_t z=Ai + del;
    uint32_t ph0=G & 255u;
    uint32_t phq=q - 8u;
    uint32_t ph=ph0 << phq;
    uint32_t midq=q - 1u;
    uint32_t bias=1u << midq;
    uint32_t bias2=bias + ph;
    uint32_t r0=z + bias2;
    uint32_t res_word = ((r0^2147483648u)>>q)-(2147483648u>>q);
    uint32_t h=G >> 8u;
    uint32_t gain=res_word + h;
    uint32_t ym=y + gain;
    uint32_t keep_sign=w & 2147483648u;
    uint32_t answer=ym | keep_sign;
    return answer;
}

uint32_t rp_exp(uint32_t w) {
    uint32_t m=w & 2147483647u;
    uint32_t raw_e=m >> 23u;
    uint32_t rel_e=raw_e - 125u;
    uint32_t too_e=rel_e >= 3u;
    if (too_e) return 0u;
    uint32_t wrong_e=rel_e & 1u;
    uint32_t hole=wrong_e != 0u;
    if (hole) return 0u;
    uint32_t man=m & 8388607u;
    uint32_t off=man - 1376256u;
    uint32_t too_off=off >= 32768u;
    if (too_off) return 0u;
    uint32_t eb=rel_e << 1u;
    uint32_t tb=off >> 13u;
    uint32_t ix=eb + tb;
    uint32_t res=off & 8191u;
    uint32_t sign=w >> 31u;
    uint32_t shift=sign * 8u;
    uint32_t ix2=ix + shift;
    uint32_t j=ix2 + 24u;
    uint32_t y=rows[j][0u];
    uint32_t meta=rows[j][1u];
    uint32_t q=meta >> 16u;
    uint32_t g=meta & 65535u;
    uint32_t G=g * res;
    uint32_t Ai=rows[j][2u];
    uint32_t Bi=rows[j][3u];
    uint32_t Ci=rows[j][4u];
    uint32_t curvh = ((Ci^2147483648u)>>13u)-(2147483648u>>13u);
    uint32_t curvl=Ci & 8191u;
    uint32_t curvp=curvh * res;
    uint32_t curvo=curvl * res;
    uint32_t curvq=curvo >> 13u;
    uint32_t curv=curvp + curvq;
    uint32_t Beff=Bi + curv;
    uint32_t delh = ((Beff^2147483648u)>>13u)-(2147483648u>>13u);
    uint32_t dell=Beff & 8191u;
    uint32_t delp=delh * res;
    uint32_t delo=dell * res;
    uint32_t delq=delo >> 13u;
    uint32_t del=delp + delq;
    uint32_t z=Ai + del;
    uint32_t ph0=G & 255u;
    uint32_t phq=q - 8u;
    uint32_t ph=ph0 << phq;
    uint32_t midq=q - 1u;
    uint32_t bias=1u << midq;
    uint32_t bias2=bias + ph;
    uint32_t r0=z + bias2;
    uint32_t res_word = ((r0^2147483648u)>>q)-(2147483648u>>q);
    uint32_t h=G >> 8u;
    uint32_t gain=res_word + h;
    uint32_t sm=0u - sign;
    uint32_t fl=gain ^ sm;
    uint32_t ga=fl - sm;
    uint32_t answer=y + ga;
    return answer;
}
