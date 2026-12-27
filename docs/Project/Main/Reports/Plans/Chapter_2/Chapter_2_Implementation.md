# Káº¿ hoáº¡ch viáº¿t ChÆ°Æ¡ng 2: CÆ¡ sá»Ÿ lÃ½ thuyáº¿t

## 1. Má»¥c tiÃªu vÃ  Ä‘á»‹nh hÆ°á»›ng

**Má»¥c Ä‘Ã­ch chÆ°Æ¡ng:** cung cáº¥p kiáº¿n thá»©c cáº§n Ä‘á»ƒ ngÆ°á»i Ä‘á»c hiá»ƒu bÃ i toÃ¡n phÃ¢n loáº¡i áº£nh ná»™i soi tai, há» backbone vÃ  cÆ¡ cháº¿ há»£p nháº¥t Ä‘Æ°á»£c kháº£o sÃ¡t, cÃ¹ng cÆ¡ sá»Ÿ Ä‘á»ƒ Ä‘á»c phÆ°Æ¡ng phÃ¡p vÃ  káº¿t quáº£ á»Ÿ cÃ¡c chÆ°Æ¡ng sau.

**Äá»™c giáº£:** ngÆ°á»i Ä‘á»c cÃ³ ná»n táº£ng ká»¹ thuáº­t báº­c Ä‘áº¡i há»c nhÆ°ng chÆ°a nháº¥t thiáº¿t quen vá»›i ConvNeXt, attention hay otoscopy.

**RÃ ng buá»™c cáº¥u trÃºc:** Ä‘á» cÆ°Æ¡ng chÃ­nh thá»©c Deep Learning chá»‰ ghi â€œChÆ°Æ¡ng 2. CÆ¡ sá»Ÿ lÃ½ thuyáº¿tâ€; dÃ¹ng khung gá»£i Ã½ cá»§a bÃ¡o cÃ¡o mÃ´n Big Data (cÃ´ng nghá»‡/kiáº¿n thá»©c, nghiÃªn cá»©u liÃªn quan, váº¥n Ä‘á» tá»“n táº¡i) lÃ m cÃ¡ch tá»• chá»©c, khÃ´ng coi Ä‘Ã¢y lÃ  rubric báº¯t buá»™c vÃ  khÃ´ng bÃª má»¥c Ä‘áº·c thÃ¹ Big Data.

**NguyÃªn táº¯c biÃªn soáº¡n:** má»—i má»¥c tráº£ lá»i má»™t cÃ¢u há»i riÃªng; chá»‰ giá»¯ khÃ¡i niá»‡m cáº§n cho má»¥c tiÃªu Ä‘á» tÃ i; phÃ¢n biá»‡t kiáº¿n thá»©c tá»« tÃ i liá»‡u, sá»± kiá»‡n trong project vÃ  nháº­n Ä‘á»‹nh tá»•ng há»£p cá»§a tÃ¡c giáº£. Pháº§n ná»n táº£ng giáº£i thÃ­ch cÆ¡ cháº¿; pháº§n nghiÃªn cá»©u liÃªn quan tá»•ng há»£p báº±ng chá»©ng; pháº§n khoáº£ng trá»‘ng suy luáº­n cÃ³ giá»›i háº¡n tá»« nghiÃªn cá»©u Ä‘Ã£ Ä‘á»‘i chiáº¿u. ChÆ°Æ¡ng 2 khÃ´ng thay ChÆ°Æ¡ng 3 hoáº·c ChÆ°Æ¡ng 4.

## 2. Quy táº¯c pháº¡m vi vÃ  Ä‘á»™ tin cáº­y

- Viáº¿t vá» **cÆ¡ sá»Ÿ lÃ½ thuyáº¿t**: áº£nh ná»™i soi tai vÃ  bÃ i toÃ¡n phÃ¢n loáº¡i; CNN; ConvNeXt/ConvNeXt-Tiny; biá»ƒu diá»…n Ä‘áº·c trÆ°ng Ä‘a táº§ng/Ä‘a tá»‰ lá»‡; cÃ¡c há» fusion vÃ  attention cÃ³ liÃªn quan; nguyÃªn lÃ½ Ä‘Ã¡nh giÃ¡ phÃ¢n loáº¡i á»Ÿ má»©c khÃ¡i niá»‡m.
- DÃ nh pháº§n **nghiÃªn cá»©u liÃªn quan** Ä‘á»ƒ tá»•ng há»£p cÃ´ng trÃ¬nh vá» phÃ¢n loáº¡i áº£nh y táº¿/ná»™i soi tai, fusion Ä‘áº·c trÆ°ng Ä‘a táº§ng, cross-attention/gated fusion vÃ  uncertainty-aware multi-model fusion. Chá»‰ giá»¯ cÃ´ng trÃ¬nh cÃ³ nguá»“n xÃ¡c minh Ä‘Æ°á»£c; khÃ´ng sao chÃ©p báº£ng káº¿t quáº£ giá»¯a dataset/protocol khÃ¡c nhau.
- DÃ nh pháº§n **váº¥n Ä‘á» tá»“n táº¡i** Ä‘á»ƒ tá»•ng há»£p háº¡n cháº¿ Ä‘Æ°á»£c há»— trá»£ bá»Ÿi tÃ i liá»‡u, rá»“i phÃ¡t biá»ƒu khoáº£ng trá»‘ng cá»§a Ä‘á» tÃ i má»™t cÃ¡ch cÃ³ giá»›i háº¡n. KhÃ´ng gá»i kiáº¿n trÃºc â€œmá»›iâ€, â€œÄ‘áº§u tiÃªnâ€, â€œtá»‘t nháº¥tâ€ náº¿u chÆ°a cÃ³ báº±ng chá»©ng truy váº¥n Ä‘á»§ rá»™ng.
- PhÃ¢n biá»‡t rÃµ: **Model D** dÃ¹ng má»™t ConvNeXt-Tiny vÃ  spatial-guided cross-attention; **Model G** lÃ  hai nhÃ¡nh ConvNeXt-Tiny + ResNet-18 vá»›i uncertainty gate vÃ  Jensenâ€“Shannon (JS) disagreement. JS lÃ  pháº§n má»Ÿ rá»™ng trong project; uncertainty gating Ä‘Æ°á»£c káº¿ thá»«a/tham kháº£o UAGF, khÃ´ng Ä‘Æ°á»£c gÃ¡n cho UAGF pháº§n JS.
- TrÃ¡nh xem attention map lÃ  báº±ng chá»©ng Ä‘á»‹nh vá»‹ tá»•n thÆ°Æ¡ng; khÃ´ng gá»i Ä‘Ã¡nh giÃ¡ trÃªn Figshare lÃ  xÃ¡c thá»±c lÃ¢m sÃ ng. NÃªu giá»›i háº¡n nguá»“n dá»¯ liá»‡u/bá»‡nh nhÃ¢n khi nguá»“n cho phÃ©p, khÃ´ng khÃ¡i quÃ¡t quÃ¡ má»©c.
- Má»i sá»‘ liá»‡u thá»±c nghiá»‡m chi tiáº¿t, ngÆ°á»¡ng MAD, sá»‘ áº£nh theo split, checkpoint/epoch, latency, metric cá»§a tá»«ng run, calibration vÃ  káº¿t quáº£ Figshare thuá»™c ChÆ°Æ¡ng 3â€“4 hoáº·c phá»¥ lá»¥c, khÃ´ng Ä‘Æ°a vÃ o ChÆ°Æ¡ng 2 trá»« vÃ­ dá»¥ giáº£i thÃ­ch Ä‘Ã£ Ä‘Æ°á»£c duyá»‡t.

## 3. DÃ n Ã½ Ä‘á» xuáº¥t

### 2.1. CÃ´ng nghá»‡ vÃ  kiáº¿n thá»©c ná»n

#### 2.1.1. áº¢nh ná»™i soi tai vÃ  bÃ i toÃ¡n phÃ¢n loáº¡i áº£nh
- Giá»›i thiá»‡u ngáº¯n áº£nh ná»™i soi tai lÃ  dá»¯ liá»‡u hÃ¬nh áº£nh dÃ¹ng quan sÃ¡t cáº¥u trÃºc tai/mÃ ng nhÄ©; nÃªu nhiá»‡m vá»¥ cá»§a Ä‘á» tÃ i lÃ  gÃ¡n nhÃ£n lá»›p tá»« áº£nh, khÃ´ng pháº£i detection, segmentation hay cháº©n Ä‘oÃ¡n lÃ¢m sÃ ng.
- Giáº£i thÃ­ch thÃ¡ch thá»©c thá»‹ giÃ¡c liÃªn quan: biáº¿n thiÃªn Ã¡nh sÃ¡ng/cháº¥t lÆ°á»£ng/Ä‘á»™ phÃ³ng Ä‘áº¡i, khÃ¡c biá»‡t giá»¯a lá»›p, máº¥t cÃ¢n báº±ng vÃ  dáº¥u hiá»‡u nhá»; chá»‰ nÃªu cÃ¡c thÃ¡ch thá»©c cÃ³ nguá»“n tham kháº£o phÃ¹ há»£p.
- KhÃ´ng trÃ¬nh bÃ y danh sÃ¡ch lá»›p, kÃ­ch thÆ°á»›c dataset hoáº·c protocol cá»¥ thá»ƒ á»Ÿ Ä‘Ã¢y; chuyá»ƒn mÃ´ táº£ nguá»“n vÃ  chá»n dá»¯ liá»‡u sang ChÆ°Æ¡ng 3.

#### 2.1.2. Máº¡ng nÆ¡-ron tÃ­ch cháº­p (CNN)
- TrÃ¬nh bÃ y phÃ©p tÃ­ch cháº­p, kernel, feature map, activation, downsampling, pooling vÃ  classification head á»Ÿ má»©c trá»±c quan/toÃ¡n há»c vá»«a Ä‘á»§.
- Giáº£i thÃ­ch vÃ¬ sao CNN phÃ¹ há»£p áº£nh: há»c Ä‘áº·c trÆ°ng cá»¥c bá»™ vÃ  phÃ¢n cáº¥p; nÃªu háº¡n cháº¿ nhÆ° phá»¥ thuá»™c dá»¯ liá»‡u, receptive field vÃ  máº¥t chi tiáº¿t khi downsampling.
- DÃ¹ng má»™t hÃ¬nh sÆ¡ Ä‘á»“ CNN tá»•ng quÃ¡t náº¿u cÃ³ nguá»“n/tá»± váº½ tá»« nguyÃªn lÃ½; khÃ´ng Ä‘Æ°a hÃ¬nh tá»« bÃ i bÃ¡o náº¿u chÆ°a kiá»ƒm tra quyá»n vÃ  nguá»“n.

#### 2.1.3. ConvNeXt vÃ  ConvNeXt-Tiny
- TÃ³m táº¯t Ä‘á»™ng cÆ¡ â€œmodernizing ConvNetsâ€ vÃ  cÃ¡c thÃ nh pháº§n chuáº©n: stem, 4 stages, depthwise convolution, inverted bottleneck/pointwise layers, LayerNorm, GELU, residual connection, downsampling, global pooling vÃ  classifier.
- LÃ m rÃµ ConvNeXt-Tiny lÃ  cáº¥u hÃ¬nh cá»§a há» ConvNeXt; cÃ¡c thÃ´ng sá»‘ kiáº¿n trÃºc Ä‘Æ°a vÃ o bÃ¡o cÃ¡o pháº£i Ä‘á»‘i chiáº¿u paper gá»‘c vÃ  implementation Ä‘ang dÃ¹ng, trÃ¡nh láº·p sai sá»‘ shape/depth trong `research_answers.md` náº¿u khÃ¡c code thá»±c táº¿.
- NÃªu khÃ¡i niá»‡m pretrained/from scratch má»™t cÃ¡ch trung tÃ­nh; protocol cá»¥ thá»ƒ cá»§a project Ä‘á»ƒ ChÆ°Æ¡ng 3.
- HÃ¬nh kiáº¿n trÃºc tá»•ng quan: láº¥y paper gá»‘c/nguá»“n phÃ¹ há»£p hoáº·c váº½ láº¡i cÃ³ trÃ­ch dáº«n; chÃº thÃ­ch stage resolution/channel chá»‰ sau khi xÃ¡c minh báº±ng paper vÃ  implementation.

#### 2.1.4. Äáº·c trÆ°ng phÃ¢n cáº¥p vÃ  Ä‘a tá»‰ lá»‡
- Äá»‹nh nghÄ©a feature map á»Ÿ cÃ¡c stage nÃ´ng/sÃ¢u; phÃ¢n biá»‡t Ä‘á»™ phÃ¢n giáº£i khÃ´ng gian vá»›i sá»‘ kÃªnh vÃ  má»©c trá»«u tÆ°á»£ng ngá»¯ nghÄ©a.
- NÃªu tiá»m nÄƒng: Ä‘áº·c trÆ°ng nÃ´ng giá»¯ chi tiáº¿t/vá»‹ trÃ­, Ä‘áº·c trÆ°ng sÃ¢u mang ngá»¯ nghÄ©a/ngá»¯ cáº£nh; Ä‘Ã¢y lÃ  xu hÆ°á»›ng tá»•ng quÃ¡t, khÃ´ng kháº³ng Ä‘á»‹nh má»i bÃ i toÃ¡n Ä‘á»u Ä‘Ãºng.
- Giáº£i thÃ­ch â€œmulti-scale/multi-level feature fusionâ€ vÃ  cÃ¡c lá»±a chá»n phá»• biáº¿n: cá»™ng, concat, weighted sum, attention/cross-attention; nÃªu yÃªu cáº§u cÄƒn chá»‰nh shape/kÃªnh vÃ  rá»§i ro lÃ m máº¥t thÃ´ng tin.
- PhÃ¢n biá»‡t thuáº­t ngá»¯ â€œmulti-scaleâ€ dÃ¹ng trong project vá»›i multi-resolution input/image pyramid náº¿u phÆ°Æ¡ng phÃ¡p chá»‰ há»£p nháº¥t stage features.

#### 2.1.5. Attention, cross-attention vÃ  gated fusion
- Giá»›i thiá»‡u scaled dot-product attention: Query, Key, Value; softmax vÃ  phÃ©p tá»•ng há»£p; trá»±c giÃ¡c truy váº¥n thÃ´ng tin giá»¯a hai biá»ƒu diá»…n.
- PhÃ¢n biá»‡t self-attention/cross-attention, má»™t chiá»u/hai chiá»u; mÃ´ táº£ residual fusion vÃ  scalar/vector gate.
- DÃ¹ng sÆ¡ Ä‘á»“ khÃ¡i niá»‡m riÃªng, chÆ°a trÃ¬nh bÃ y forward cá»¥ thá»ƒ cá»§a Model D (Ä‘á»ƒ ChÆ°Æ¡ng 3). Náº¿u sÆ¡ Ä‘á»“ cÃ³ gáº¯n stage3/stage4, ghi lÃ  sÆ¡ Ä‘á»“ liÃªn há»‡ vá»›i Ä‘á» tÃ i vÃ  dáº«n sang má»¥c phÆ°Æ¡ng phÃ¡p.

#### 2.1.6. Há»£p nháº¥t nhiá»u mÃ´ hÃ¬nh vÃ  Ä‘á»™ báº¥t Ä‘á»‹nh dá»± Ä‘oÃ¡n
- Giáº£i thÃ­ch ensemble/late fusion, xÃ¡c suáº¥t lá»›p, entropy, confidence/uncertainty vÃ  vai trÃ² cá»§a gate theo tá»«ng máº«u.
- NÃªu Jensenâ€“Shannon divergence (JSD) nhÆ° Ä‘á»™ Ä‘o báº¥t Ä‘á»“ng giá»¯a cÃ¡c phÃ¢n phá»‘i xÃ¡c suáº¥t; viáº¿t cÃ´ng thá»©c vá»›i hai phÃ¢n phá»‘i vÃ  trung bÃ¬nh há»—n há»£p, giáº£i thÃ­ch miá»n giÃ¡ trá»‹ theo quy Æ°á»›c log.
- KhÃ´ng trá»™n JSD vá»›i JS loss/JS distance náº¿u implementation khÃ´ng tÆ°Æ¡ng á»©ng; xÃ¡c minh Ä‘Ãºng Ä‘á»‹nh nghÄ©a, log base, detach/gradient vÃ  vá»‹ trÃ­ tÃ­nh trong code Model G trÆ°á»›c khi ghi.
- NÃªu calibration lÃ  má»©c Ä‘á»™ phÃ¹ há»£p giá»¯a confidence vÃ  táº§n suáº¥t Ä‘Ãºng; chá»‰ giá»›i thiá»‡u khÃ¡i niá»‡m ECE/Brier náº¿u thá»±c sá»± dÃ¹ng vÃ  cÃ³ nguá»“n tá»‘t. Chi tiáº¿t cÃ´ng thá»©c/chá»‰ sá»‘ Ä‘Æ°á»£c dÃ¹ng chÃ­nh thá»©c Ä‘áº·t á»Ÿ ChÆ°Æ¡ng 3.3.

#### 2.1.7. NguyÃªn táº¯c Ä‘Ã¡nh giÃ¡ phÃ¢n loáº¡i áº£nh
- Giá»›i thiá»‡u confusion matrix, accuracy, precision, recall, F1; phÃ¢n biá»‡t micro/macro/weighted averaging vÃ  vÃ¬ sao macro phÃ¹ há»£p khi quan tÃ¢m cÃ¡c lá»›p ngang nhau/máº¥t cÃ¢n báº±ng.
- Chá»‰ nÃªu ROC-AUC, ECE, latency, tham sá»‘ náº¿u Ä‘Æ°á»£c xÃ¡c nháº­n lÃ  chá»‰ sá»‘ sáº½ bÃ¡o cÃ¡o; trÃ¡nh liá»‡t kÃª quÃ¡ má»©c.
- Äá»‹nh nghÄ©a tá»•ng quan, chÆ°a Ä‘Æ°a cÃ´ng thá»©c chi tiáº¿t Ä‘áº§y Ä‘á»§ hoáº·c káº¿t quáº£ run; ChÆ°Æ¡ng 3.3 quy Ä‘á»‹nh cÃ´ng thá»©c, cÃ¡ch tÃ­nh Ä‘a lá»›p, ngÆ°á»¡ng vÃ  protocol cá»¥ thá»ƒ.

### 2.2. CÃ¡c nghiÃªn cá»©u liÃªn quan

Tá»• chá»©c theo chá»§ Ä‘á», khÃ´ng liá»‡t kÃª tuáº§n tá»± tá»«ng paper. Má»—i nhÃ³m theo máº¡ch: cÃ¢u há»i/bÃ i toÃ¡n â†’ cÃ¡ch tiáº¿p cáº­n â†’ báº±ng chá»©ng trong Ä‘Ãºng protocol cá»§a paper â†’ giá»›i háº¡n â†’ liÃªn há»‡ vá»›i Ä‘á» tÃ i. Ma tráº­n chá»‰ lÃ  cÃ´ng cá»¥ tra cá»©u; sau báº£ng cáº§n tá»•ng há»£p xu hÆ°á»›ng, Ä‘iá»ƒm báº¥t Ä‘á»“ng vÃ  háº¡n cháº¿ chung. Má»—i claim/con sá»‘ pháº£i gáº¯n nguá»“n; náº¿u paper khÃ´ng nÃªu thÃ´ng tin thÃ¬ ghi â€œkhÃ´ng nÃªuâ€, khÃ´ng suy Ä‘oÃ¡n. KhÃ´ng so trá»±c tiáº¿p con sá»‘ giá»¯a dataset, split, pretrained protocol hoáº·c metric khÃ¡c nhau.

Ghi nguá»“n tÃ¬m kiáº¿m, cá»¥m tá»« tÃ¬m kiáº¿m, ngÃ y tÃ¬m vÃ  tiÃªu chÃ­ chá»n/loáº¡i náº¿u thÃ´ng tin cÃ²n lÆ°u. KhÃ´ng bá»‹a sá»‘ lÆ°á»£ng paper Ä‘Ã£ sÃ ng lá»c; nÃªu rÃµ pháº¡m vi nguá»“n Ä‘Ã£ Ä‘á»c. Báº£ng tá»•ng há»£p gá»“m: cÃ´ng trÃ¬nh/nÄƒm, bÃ i toÃ¡n vÃ  dá»¯ liá»‡u, backbone/fusion, thiáº¿t láº­p Ä‘Ã¡nh giÃ¡, káº¿t quáº£ theo paper, háº¡n cháº¿ liÃªn quan, má»©c liÃªn quan.

#### 2.2.1. Há»c sÃ¢u cho phÃ¢n loáº¡i áº£nh ná»™i soi tai
- Tá»•ng há»£p nghiÃªn cá»©u chuyÃªn biá»‡t otoscopy/tympanic membrane vÃ  cÃ´ng trÃ¬nh phÃ¢n loáº¡i áº£nh y táº¿ liÃªn quan.
- Æ¯u tiÃªn cÃ´ng trÃ¬nh cÃ³ peer-review/full text vÃ  thÃ´ng tin dataset/protocol rÃµ; nÃªu dá»¯ liá»‡u, backbone, split/validation, metric chÃ­nh Ä‘Ãºng theo nguá»“n.
- CÃ³ thá»ƒ Ä‘Æ°a DBCANet vÃ  nghiÃªn cá»©u otoscopy tÆ°Æ¡ng á»©ng vÃ o nhÃ³m nÃ y sau khi kiá»ƒm tra láº¡i full text, dá»¯ liá»‡u, thiáº¿t káº¿ vÃ  citation.

#### 2.2.2. Há»£p nháº¥t Ä‘áº·c trÆ°ng Ä‘a táº§ng/Ä‘a nhÃ¡nh trong phÃ¢n loáº¡i áº£nh
- Tá»•ng há»£p cÃ¡c cÃ¡ch concat, weighted fusion, cross-scale/cross-attention, dual-backbone vÃ  gated fusion.
- Äáº·t CTRL-F, H-ConvNeXtâ€“Swin, AMFF/SAMC hoáº·c cÃ´ng trÃ¬nh phÃ¹ há»£p vÃ o nhÃ³m theo Ä‘Ãºng cÆ¡ cháº¿ thá»±c táº¿; nÃªu rÃµ khÃ¡c biá»‡t vá» sá»‘ nhÃ¡nh, backbone, pretrained, hÆ°á»›ng attention, domain vÃ  protocol.
- Chá»‰ mÃ´ táº£ Model D/G á»Ÿ má»©c Ä‘á»‘i chiáº¿u ngáº¯n; Ä‘áº·c táº£ thiáº¿t káº¿ cá»§a project thuá»™c ChÆ°Æ¡ng 3.

#### 2.2.3. Fusion dá»±a trÃªn uncertainty vÃ  disagreement
- Tá»•ng há»£p ensemble uncertainty-aware vÃ  UAGF: uncertainty signal, cÃ¡ch táº¡o trá»ng sá»‘, fusion vÃ  downstream classifier theo paper.
- Äá»‘i chiáº¿u má»©c khÃ¡i niá»‡m vá»›i Model G: UAGF lÃ  prior art cho uncertainty gate; JSD disagreement thuá»™c pháº§n má»Ÿ rá»™ng project náº¿u source/code xÃ¡c nháº­n.
- NÃªu rÃµ domain, sá»‘ backbone, pretrained vÃ  pipeline khÃ¡c; khÃ´ng dÃ¹ng káº¿t quáº£ UAGF lÃ m baseline sá»‘ trá»±c tiáº¿p cho Ä‘á» tÃ i.

### 2.3. CÃ¡c váº¥n Ä‘á» tá»“n táº¡i vÃ  khoáº£ng trá»‘ng nghiÃªn cá»©u

- Tá»•ng há»£p háº¡n cháº¿ cÃ³ dáº«n chá»©ng: dá»¯ liá»‡u otoscopy háº¡n cháº¿/khÃ¡c miá»n; Ä‘áº·c trÆ°ng tá»•n thÆ°Æ¡ng nhá» cÃ³ thá»ƒ máº¥t sau pooling; fusion cÃ³ thá»ƒ lÃ m máº¥t cáº¥u trÃºc khÃ´ng gian; dual-branch/uncertainty fusion tÄƒng chi phÃ­ vÃ  cáº§n protocol Ä‘Ã¡nh giÃ¡/hiá»‡u chuáº©n cáº©n tháº­n.
- PhÃ¢n biá»‡t â€œháº¡n cháº¿ trong paper Ä‘Ã£ Ä‘á»câ€ vá»›i â€œkhoáº£ng trá»‘ng trong pháº¡m vi tÃ¬m kiáº¿mâ€; khÃ´ng suy ra â€œchÆ°a tá»«ng cÃ³ nghiÃªn cá»©uâ€.
- PhÃ¡t biá»ƒu khoáº£ng trá»‘ng tháº­n trá»ng: cáº§n kháº£o sÃ¡t cÃ³ kiá»ƒm soÃ¡t cÃ¡c chiáº¿n lÆ°á»£c fusion trÃªn ConvNeXt-Tiny cho phÃ¢n loáº¡i áº£nh ná»™i soi tai, vá»›i kiá»ƒm soÃ¡t near-duplicate theo nhÃ³m/biáº¿n Ä‘á»•i vÃ  Ä‘Ã¡nh giÃ¡ nguá»“n má»Ÿ rá»™ng; Model D/G lÃ  cÃ¡c cáº¥u hÃ¬nh Ä‘Æ°á»£c kháº£o sÃ¡t, khÃ´ng gá»i lÃ  phÃ¡t minh má»›i.
- Náº¿u Ä‘Æ°a claim Figshare hoáº·c group-dihedral split thÃ nh Ä‘iá»ƒm khÃ¡c biá»‡t, trÃ­ch dáº«n tÃ i liá»‡u vÃ  giá»›i háº¡n kiá»ƒm toÃ¡n dá»¯ liá»‡u; nÃªu rÃµ thiáº¿u patient ID náº¿u váº«n Ä‘Ãºng á»Ÿ protocol hiá»‡n hÃ nh.
- Káº¿t thÃºc báº±ng cáº§u ná»‘i sang ChÆ°Æ¡ng 3: chuyá»ƒn cÃ¡c khÃ¡i niá»‡m/quan sÃ¡t liÃªn quan thÃ nh yÃªu cáº§u bÃ i toÃ¡n, cáº¥u hÃ¬nh mÃ´ hÃ¬nh vÃ  protocol Ä‘Ã¡nh giÃ¡.

### 2.4. Tiá»ƒu káº¿t chÆ°Æ¡ng

TÃ³m táº¯t ná»n táº£ng CNN/ConvNeXt, Ä‘áº·c trÆ°ng Ä‘a táº§ng, attention/fusion vÃ  Ä‘Ã¡nh giÃ¡; tá»•ng há»£p xu hÆ°á»›ng nghiÃªn cá»©u vÃ  khoáº£ng trá»‘ng cÃ³ cÄƒn cá»©; dáº«n sang phÆ°Æ¡ng phÃ¡p á»Ÿ ChÆ°Æ¡ng 3. KhÃ´ng nháº¯c sá»‘ Ä‘iá»ƒm thá»±c nghiá»‡m chi tiáº¿t hoáº·c tuyÃªn bá»‘ mÃ´ hÃ¬nh tháº¯ng.

## 4. CÄƒn cá»© nguá»“n vÃ  thá»© tá»± Æ°u tiÃªn

1. Paper gá»‘c ConvNeXt vÃ  cÃ¡c paper gá»‘c vá» khÃ¡i niá»‡m Ä‘Æ°á»£c sá»­ dá»¥ng.
2. Full text cÃ´ng trÃ¬nh liÃªn quan; code chÃ­nh thá»©c chá»‰ dÃ¹ng Ä‘á»ƒ xÃ¡c minh implementation, khÃ´ng thay tháº¿ báº±ng chá»©ng paper khi mÃ´ táº£ claim/káº¿t quáº£.
3. TÃ i liá»‡u ná»™i bá»™ dá»± Ã¡n: `Architecture.md`, `Synthesis_Matrix.md`, `Dataset_Selection.md`, `Metrics.md`, `Questions.md`, `research_answers.md`, `OutlinePaper.docx` vÃ  source code/artifacts.
4. Logs/CSV/checkpoint chá»‰ dÃ¹ng Ä‘á»ƒ xÃ¡c minh tÃ¬nh tráº¡ng/káº¿t quáº£ thá»±c nghiá»‡m, khÃ´ng láº¥y lÃ m cÆ¡ sá»Ÿ cho kiáº¿n thá»©c ná»n.
5. Thá»© tá»± khá»‘ng cháº¿ khi nguá»“n báº¥t Ä‘á»“ng: code/artifact hiá»‡n hÃ nh cho Ä‘iá»u project Ä‘Ã£ cháº¡y; paper gá»‘c/full text cho kiáº¿n thá»©c/phÆ°Æ¡ng phÃ¡p cÃ´ng bá»‘; tÃ i liá»‡u ná»™i bá»™ lÃ  chá»‰ dáº«n/ghi chÃº cáº§n Ä‘á»‘i chiáº¿u.

## 5. Viá»‡c cáº§n lÃ m trÆ°á»›c khi viáº¿t

1. Äá»c `OutlinePaper.docx` vÃ  `Questions.md`; láº¥y pháº§n tráº£ lá»i vá» backbone, fusion, dataset, protocol vÃ  cÃ¡c giai Ä‘oáº¡n, nhÆ°ng xÃ¡c minh má»i chi tiáº¿t ká»¹ thuáº­t.
2. Äá»‘i chiáº¿u `research_answers.md` vá»›i code hiá»‡n hÃ nh cho ConvNeXt shapes, Model D, Model G/JSD, UAGF vÃ  cÃ¡c metric; ghi danh sÃ¡ch claim cáº§n sá»­a/loáº¡i.
3. XÃ¡c Ä‘á»‹nh bá»™ paper chÃ­nh cho 2.2; má»Ÿ full text/PDF local, ghi citation Ä‘áº§y Ä‘á»§, nÄƒm, domain, dataset, split, pretrained, fusion, metrics vÃ  limitation.
4. Äá»‘i chiáº¿u `Synthesis_Matrix.md` Ä‘á»ƒ khÃ´ng bá» sÃ³t prior art/khÃ´ng láº·p claim novelty; xÃ¡c minh claim qua paper chá»© khÃ´ng chá»‰ dá»±a ma tráº­n.
5. RÃ  `Metrics.md`, `Dataset_Selection.md`, `Architecture.md` vÃ  cÃ¡c artifact hiá»‡n hÃ nh Ä‘á»ƒ Ä‘á»‹nh ranh giá»›i giá»¯a lÃ½ thuyáº¿t ChÆ°Æ¡ng 2 vÃ  protocol/káº¿t quáº£ ChÆ°Æ¡ng 3â€“4.
6. Chá»‘t danh sÃ¡ch hÃ¬nh/báº£ng: sÆ¡ Ä‘á»“ CNN/ConvNeXt, sÆ¡ Ä‘á»“ khÃ¡i niá»‡m fusion náº¿u há»¯u Ã­ch, báº£ng tá»•ng quan nghiÃªn cá»©u. Má»i hÃ¬nh tá»± váº½ hoáº·c phá»ng dá»±ng cáº§n ghi â€œtÃ¡c giáº£ tá»•ng há»£p/váº½ láº¡i theo [nguá»“n]â€; khÃ´ng chá»¥p hÃ¬nh sáº£n pháº©m/báº£ng tá»« paper mÃ  thiáº¿u citation.
7. Chuáº©n hÃ³a BibTeX/key/citation theo `.bib` hiá»‡n cÃ³; khÃ´ng thÃªm tham kháº£o chÆ°a Ä‘á»c/xÃ¡c minh.8. Láº­p ma tráº­n bao phá»§: cÃ¢u há»i ngÆ°á»i Ä‘á»c â†’ má»¥c con â†’ luáº­n Ä‘iá»ƒm/giáº£i thÃ­ch â†’ báº±ng chá»©ng/nguá»“n â†’ giá»›i háº¡n â†’ Ä‘áº§u ra dá»± kiáº¿n.
9. Láº­p sá»• claim cho luáº­n Ä‘iá»ƒm ká»¹ thuáº­t/dá»± Ã¡n: phÃ¡t biá»ƒu, nguá»“n, pháº¡m vi/phiÃªn báº£n/ngÃ y, tráº¡ng thÃ¡i xÃ¡c minh vÃ  viá»‡c cÃ²n cáº§n kiá»ƒm tra.
10. Ghi nguá»“n tÃ¬m kiáº¿m, tá»« khÃ³a, ngÃ y tÃ¬m, tiÃªu chÃ­ chá»n/loáº¡i chá»‰ khi cÃ³ dá»¯ liá»‡u thá»±c; khÃ´ng tá»± táº¡o sá»‘ lÆ°á»£ng káº¿t quáº£ tÃ¬m kiáº¿m.
11. Vá»›i tá»«ng paper, ghi rÃµ Ä‘iá»u kiá»‡n Ä‘Ã¡nh giÃ¡; trÆ°á»ng khÃ´ng Ä‘Æ°á»£c bÃ¡o cÃ¡o pháº£i Ä‘Ã¡nh dáº¥u â€œkhÃ´ng nÃªuâ€, khÃ´ng suy Ä‘oÃ¡n.
12. Vá»›i má»—i báº£ng/hÃ¬nh, chá»‘t má»¥c Ä‘Ã­ch, nguá»“n gá»‘c, cÃ¡ch táº¡o, caption vÃ  citation.
13. Kiá»ƒm tra hai chiá»u citation trong ná»™i dung â†” má»¥c tÃ i liá»‡u tham kháº£o.

## 6. HÆ°á»›ng xá»­ lÃ½ nguá»“n hiá»‡n cÃ³

- `OutlinePaper.docx` vÃ  `Questions.md`: dÃ¹ng nhÆ° báº£n tÃ³m táº¯t Ã½ tÆ°á»Ÿng/cÃ¢u há»i hÆ°á»›ng dáº«n, khÃ´ng xem má»i cÃ¢u tráº£ lá»i trong Ä‘Ã³ lÃ  dá»¯ kiá»‡n Ä‘Ã£ tháº©m Ä‘á»‹nh.
- `logs/backup`: chá»‰ rÃ  khi cáº§n truy váº¿t protocol/káº¿t quáº£; khÃ´ng Ä‘Æ°a hÃ ng loáº¡t káº¿t quáº£ MAD vÃ o chÆ°Æ¡ng lÃ½ thuyáº¿t.
- `Architecture.md`/`Metrics.md`/`Dataset_Selection.md`: cáº£nh giÃ¡c cÃ¡c pháº§n ghi â€œsnapshot lá»‹ch sá»­â€; Æ°u tiÃªn protocol/artifact hiá»‡n hÃ nh, khÃ´ng bÃª sá»‘ cÅ©.
- `Synthesis_Matrix.md`: dÃ¹ng Ä‘á»ƒ tÃ¬m prior art vÃ  ranh giá»›i claim; má»—i paper pháº£i Ä‘Æ°á»£c kiá»ƒm chá»©ng qua nguá»“n gá»‘c trÆ°á»›c khi viáº¿t.

## 7. Äá»‹nh dáº¡ng Ä‘á» xuáº¥t trong LaTeX

- DÃ¹ng `\chapter{CÆ¡ sá»Ÿ lÃ½ thuyáº¿t}`.
- DÃ¹ng `\section{CÃ´ng nghá»‡ vÃ  kiáº¿n thá»©c ná»n}`, `\section{CÃ¡c nghiÃªn cá»©u liÃªn quan}`, `\section{CÃ¡c váº¥n Ä‘á» tá»“n táº¡i vÃ  khoáº£ng trá»‘ng nghiÃªn cá»©u}`, `\section{Tiá»ƒu káº¿t chÆ°Æ¡ng}`; cÃ¡c má»¥c con nhÆ° dÃ n Ã½.
- Giá»¯ nháº¥t quÃ¡n vá»›i style vÃ  lá»‡nh trÃ­ch dáº«n cá»§a `MauBaoCao_Latex_Test`; kiá»ƒm tra labels, references, figures, table widths vÃ  encoding.
- KhÃ´ng bÃª structure â€œdoanh nghiá»‡p/W5H2/Mendeley/Zoteroâ€ cá»§a plan mÃ´n PPNCKH cÅ©. Chá»‰ mÆ°á»£n nguyÃªn táº¯c tá»• chá»©c cÃ´ng nghá»‡ â†’ related work â†’ gap tá»« cáº¥u trÃºc Big Data.

## 8. Kiá»ƒm tra cháº¥t lÆ°á»£ng trÆ°á»›c nghiá»‡m thu

- Kiá»ƒm tra Ä‘á»™ phá»§: má»i cÃ¢u há»i chÃ­nh cÃ³ má»¥c tráº£ lá»i; má»—i má»¥c lÃ m Ä‘Ãºng vai trÃ², khÃ´ng láº·p hoáº·c láº¥n chÆ°Æ¡ng khÃ¡c.
- Truy váº¿t claim: luáº­n Ä‘iá»ƒm ká»¹ thuáº­t/related work cÃ³ nguá»“n phÃ¹ há»£p; tÃ¡ch Ñ„Ð°ÐºÑ‚ tá»« paper, Ñ„Ð°ÐºÑ‚ tá»« project vÃ  diá»…n giáº£i cá»§a tÃ¡c giáº£.
- Related work Ä‘Æ°á»£c tá»•ng há»£p theo chá»§ Ä‘á»/váº¥n Ä‘á», khÃ´ng biáº¿n thÃ nh danh sÃ¡ch paper; so sÃ¡nh chá»‰ khi protocol tÆ°Æ¡ng thÃ­ch.
- Kiá»ƒm tra thuáº­t ngá»¯, kÃ½ hiá»‡u, cÃ´ng thá»©c vÃ  ranh giá»›i Model D/Model G/UAGF/JS; nÃªu rÃµ báº¥t Ä‘á»‹nh vÃ  háº¡n cháº¿.
- Kiá»ƒm tra hÃ¬nh/báº£ng: Ä‘Æ°á»£c dáº«n trong ná»™i dung, caption Ä‘á»§ nghÄ©a, nguá»“n/provenance rÃµ, khÃ´ng kháº³ng Ä‘á»‹nh vÆ°á»£t dá»¯ liá»‡u.
- Kiá»ƒm tra citation â†” bibliography, BibTeX, label/ref, encoding, bá»‘ cá»¥c LaTeX vÃ  cáº£nh bÃ¡o compile.
- Kiá»ƒm tra khÃ´ng trÃ¹ng ná»™i dung quy trÃ¬nh/káº¿t quáº£ thuá»™c ChÆ°Æ¡ng 3â€“4.

## 9. TiÃªu chÃ­ nghiá»‡m thu plan/ChÆ°Æ¡ng 2

- DÃ n Ã½ theo cáº¥u trÃºc Ä‘Æ°á»£c ngÆ°á»i dáº¡y Big Data gá»£i Ã½, nhÆ°ng phÃ¹ há»£p Ä‘á» tÃ i áº£nh ná»™i soi tai vÃ  khÃ´ng xung Ä‘á»™t cáº¥u trÃºc chÃ­nh thá»©c Deep Learning.
- Má»—i má»¥c cÃ³ má»¥c Ä‘Ã­ch, ná»™i dung cá»‘t lÃµi, ranh giá»›i chÆ°Æ¡ng vÃ  nguá»“n dá»± kiáº¿n.
- KhÃ¡i niá»‡m Model D/Model G/UAGF/JSD chÃ­nh xÃ¡c; khÃ´ng nháº­p nháº±ng contribution hay claim novelty.
- Related work cÃ³ tá»•ng há»£p so sÃ¡nh theo chá»§ Ä‘á», dáº«n nguá»“n Ä‘áº§y Ä‘á»§, khÃ´ng so Ä‘iá»ƒm khÃ¡c protocol.
- KhÃ´ng cÃ³ dá»¯ kiá»‡n chÆ°a xÃ¡c minh, sá»‘ liá»‡u/snapshot lá»—i thá»i, hÃ¬nh thiáº¿u nguá»“n, hoáº·c trÃ¹ng láº·p náº·ng vá»›i ChÆ°Æ¡ng 3â€“4.
- Plan Ä‘Æ°á»£c lÆ°u á»Ÿ `docs/Project/Main/Reports/Plans/Chapter_2/Chapter_2_Implementation.md`; chÆ°a sá»­a `chuong2.tex` hay file bÃ¡o cÃ¡o khÃ¡c trong yÃªu cáº§u nÃ y.




---

## 10. HÆ°á»›ng dáº«n bá»• sung: TrÃ­ch xuáº¥t vÃ  sá»­ dá»¥ng hÃ¬nh áº£nh tá»« OutlinePaper.docx

`OutlinePaper.docx` chá»©a 17 hÃ¬nh áº£nh minh há»a pipeline vÃ  kiáº¿n trÃºc cÃ¡c model. HÃ¬nh áº£nh nÃ y cÃ³ thá»ƒ sá»­ dá»¥ng trá»±c tiáº¿p cho ChÆ°Æ¡ng 2 vÃ¬ Ä‘Ã¢y lÃ  tÃ i liá»‡u ná»™i bá»™ do tÃ¡c giáº£ táº¡o.

### Danh sÃ¡ch hÃ¬nh Ä‘á» xuáº¥t cho ChÆ°Æ¡ng 2:

**HÃ¬nh 2.1 - ConvNeXt Block:**
- TrÃ­ch tá»« `OutlinePaper.docx` pháº§n giáº£i thÃ­ch cáº¥u trÃºc block (depthwise conv 7Ã—7, LayerNorm, inverted bottleneck, GELU, residual)
- Caption: "Cáº¥u trÃºc ConvNeXt Block (Nguá»“n: tÃ¡c giáº£ tá»•ng há»£p)"

**HÃ¬nh 2.2 - Kiáº¿n trÃºc ConvNeXt-Tiny:**
- TrÃ­ch tá»« `OutlinePaper.docx` cÃ¢u 1 vá» pipeline gá»‘c
- Hiá»ƒn thá»‹ stem â†’ 4 stages (3-3-9-3 blocks) â†’ classification head
- Caption: "Kiáº¿n trÃºc ConvNeXt-Tiny tá»•ng quan (Nguá»“n: tÃ¡c giáº£)"

**HÃ¬nh 2.3 - SÆ¡ Ä‘á»“ CNN cÆ¡ báº£n (tÃ¹y chá»n):**
- Náº¿u cáº§n minh há»a khÃ¡i niá»‡m CNN, cÃ³ thá»ƒ váº½ Ä‘Æ¡n giáº£n: conv â†’ activation â†’ pooling â†’ fc
- Hoáº·c bá» náº¿u ngÆ°á»i Ä‘á»c Ä‘Ã£ quen

**HÃ¬nh 2.4 - CÆ¡ cháº¿ Cross-Attention:**
- TrÃ­ch tá»« `OutlinePaper.docx` pháº§n Model D (cÃ¢u 3)
- Hiá»ƒn thá»‹ Q (stage 4), K/V (stage 3), attention scores, softmax
- Caption: "CÆ¡ cháº¿ cross-attention trong SGA-Fusion (Nguá»“n: tÃ¡c giáº£)"

**HÃ¬nh 2.5 - So sÃ¡nh cÃ¡c cÆ¡ cháº¿ fusion:**
- CÃ³ thá»ƒ tham kháº£o cÃ¡c hÃ¬nh Model B/C/D trong `OutlinePaper.docx`
- Hoáº·c váº½ sÆ¡ Ä‘á»“ so sÃ¡nh: concat vs weighted vs cross-attention
- Caption: "So sÃ¡nh cÃ¡c cÆ¡ cháº¿ há»£p nháº¥t Ä‘a táº§ng (Nguá»“n: tÃ¡c giáº£ tá»•ng há»£p)"

**Báº£ng 2.1 - So sÃ¡nh nghiÃªn cá»©u liÃªn quan:**
- Tá»•ng há»£p tá»« `Synthesis_Matrix.md`: tÃªn, nÄƒm, backbone, fusion, dataset, F1/accuracy, háº¡n cháº¿
- CÃ¡c cá»™t: NghiÃªn cá»©u | NÄƒm | Backbone | Fusion | Dataset | Káº¿t quáº£ | Háº¡n cháº¿
- Chá»‰ liá»‡t kÃª 6-8 nghiÃªn cá»©u chÃ­nh (AMFF-Net, SAMC, CTRL-F, H-ConvNeXt-Swin, FPT, UAGF, Panicker, DBCANet)

### Quy trÃ¬nh export hÃ¬nh tá»« docx:

1. Má»Ÿ `OutlinePaper.docx` trong Word
2. Click chuá»™t pháº£i vÃ o hÃ¬nh â†’ Save as Picture â†’ chá»n PNG hoáº·c PDF
3. Äáº·t vÃ o `docs/Project/Main/Reports/MauBaoCao_Latex_Test/figures/`
4. Äáº·t tÃªn: `convnext_block.png`, `convnext_tiny_arch.png`, `cross_attention.png`, v.v.
5. Trong LaTeX, dÃ¹ng:
```latex
\begin{figure}[htbp]
\centering
\includegraphics[width=0.8\textwidth]{figures/convnext_block.png}
\caption{Cáº¥u trÃºc ConvNeXt Block (Nguá»“n: tÃ¡c giáº£ tá»•ng há»£p)}
\label{fig:convnext_block}
\end{figure}
```

### LÆ°u Ã½ vá» nguá»“n vÃ  citation:

- HÃ¬nh tá»« `OutlinePaper.docx`: ghi "Nguá»“n: tÃ¡c giáº£" hoáº·c "Nguá»“n: tÃ¡c giáº£ tá»•ng há»£p"
- HÃ¬nh váº½ láº¡i theo paper: ghi "Nguá»“n: váº½ láº¡i theo [citation paper gá»‘c]"
- KhÃ´ng chá»¥p trá»±c tiáº¿p hÃ¬nh tá»« paper ngoÃ i mÃ  thiáº¿u quyá»n sá»­ dá»¥ng
- Náº¿u dÃ¹ng cÃ´ng thá»©c/sÆ¡ Ä‘á»“ tá»« paper gá»‘c ConvNeXt~\cite{liu2022convnet}, pháº£i cÃ³ citation trong caption

