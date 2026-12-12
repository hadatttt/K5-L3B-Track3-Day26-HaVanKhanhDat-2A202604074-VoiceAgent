# Đánh giá end-to-end — Trợ lý Căn cước

Mục 1 đo phần tra cứu, không cần mạng. Mục 2 và 3 đo cả pipeline thật, nhưng **câu hỏi do giọng máy (Piper)
đọc**, trừ phần "Phiên giọng người" ở cuối mục 2.

## 1. Retrieval offline

```text
Retrieval accuracy: 94% (34/36)
```

| Lần đo | Bộ câu hỏi | Kết quả |
| --- | --- | ---: |
| Trước khi sửa heading | 27 câu ban đầu | 74% (20/27) |
| Sau khi sửa 6 heading | 9 câu mới, viết sau khi đã chốt heading | 89% (8/9) |
| Sau khi sửa 6 heading | Cả bộ 36 câu | 94% (34/36) |

Sáu heading được sửa dựa trên chính các câu sai của bộ 27 câu, nên điểm của bộ đó hơi lạc quan. 89% trên 9
câu mới là ước lượng sát hơn, dù mẫu nhỏ.

## 2. Kết quả bằng giọng nói

Cách đo (ngày 12/12/2026): `python eval/voice_sim.py eval` cho Piper đọc từng câu rồi đưa âm thanh vào
`run_bot` thay cho mic. VAD, STT, LLM, tra cứu và TTS đều chạy thật; hai cột STT và câu trả lời chép nguyên từ
transcript. 4 câu viết không dấu được đọc có dấu.

Giới hạn cần biết khi đọc số: giọng máy rõ, không tạp âm, không qua mic và loa, nên kết quả nghe dễ hơn giọng
người. Cột "Đúng tài liệu?" do Claude Code chấm bằng cách so với `knowledge/faq.md`. "Có" nghĩa là ý chính đúng;
chi tiết thừa ghi ở cột cuối. Bảng là lần đo sau khi sửa (mục 4).

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | thẻ căn cước nghĩa là sao | Thẻ căn cước nghĩa là sao? | Thẻ căn cước là giấy tờ tùy thân của công dân Việt Nam, chứa thông tin cá nhân và được cấp bởi cơ quan quản lý căn cước. | Có | 5.7 s |
| 2 | mấy tuổi phải đi làm căn cước | Mấy tuổi phải đi làm căn cước? | Từ 14 tuổi trở lên, công dân có thể làm thẻ căn cước lần đầu. | Không | Nói "có thể làm", thiếu ý bắt buộc; 3.2 s |
| 3 | con em mới 3 tuổi, trẻ nhỏ dưới 6 tuổi làm căn cước kiểu gì | Con em mới 3 tuổi, trẻ nhỏ dưới 6 tuổi làm căn cước kiểu gì? | Trẻ dưới 6 tuổi không cần chụp vân tay hay ảnh; phụ huynh hoặc người đại diện làm thủ tục qua cổng dịch vụ công hoặc ứng dụng VNeID và nộp giấy tờ chứng minh quan hệ. | Có | Tự thêm giấy tờ chứng minh quan hệ; 4.3 s |
| 4 | bé nhà mình 10 tuổi có phải đi cùng bố mẹ lên công an không | Bé nhà mình 10 tuổi có phải đi cùng bố mẹ lên công an không? | Trẻ từ 6 đến dưới 14 tuổi phải đi cùng người đại diện hợp pháp (bố mẹ) đến công an để chụp ảnh và lấy sinh trắc học. Người đại diện sẽ thực hiện thủ tục thay cho trẻ. | Có | 7.5 s |
| 5 | lam can cuoc o dau vay | Làm căn cước ở đâu vậy? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có thể hỏi về quy trình làm thẻ căn cước. | Không | Từ chối dù có trong tài liệu: query khớp nhầm mục; 3.0 s |
| 6 | đi làm rồi bao nhiêu ngày thì lấy được thẻ | Đi làm rồi bao nhiêu ngày thì lấy được thẻ? | Thẻ căn cước sẽ được cấp trong vòng 7 ngày làm việc kể từ ngày cơ quan công an nhận đủ hồ sơ. | Có | 3.0 s |
| 7 | lần đầu đi làm thì quy trình thế nào | Lần đầu đi làm thì quy trình thế nào? | Với người từ đủ 14 tuổi, công an sẽ kiểm tra thông tin trong cơ sở dữ liệu, chụp ảnh, lấy vân tay và mống mắt, sau đó bạn ký phiếu và nhận giấy hẹn trả thẻ. | Có | 13.2 s |
| 8 | đến tuổi nào thì phải đổi thẻ | Đến tuổi nào thì phải đổi thẻ? | Bạn phải đổi thẻ khi đủ 14, 25, 40 và 60 tuổi. | Có | 4.3 s |
| 9 | em 24 tuổi đi đổi sớm luôn được không | Em 24 tuổi đi đổi sớm luôn được không? | Theo quy định, đổi thẻ được thực hiện khi bạn đủ 25 tuổi, vì vậy ở 24 tuổi chưa thể đổi sớm. | Không | Không tra tài liệu, trả lời ngược tài liệu; 3.0 s |
| 10 | thẻ của tôi bị in sai thông tin | Thẻ của tôi bị im sai thông tin. | Bạn có thể đến cơ quan công an để đổi thẻ vì thẻ in sai thông tin, không phải trả phí. | Có | 3.5 s |
| 11 | em lỡ làm rơi mất căn cước rồi giờ làm lại sao | Em lỡ làm rơi mất căn cước rồi giờ làm lại sao? | Bạn có thể đăng ký cấp lại thẻ căn cước qua cổng dịch vụ công hoặc đến cơ quan công an, lệ phí hiện tại là 35 nghìn đồng. | Có |  |
| 12 | huong dan xin cap lai tren vneid | Hướng dẫn xin cấp lại trên VNeID. | Đăng nhập VNeID, vào mục Thủ tục hành chính, chọn Cấp lại thẻ Căn cước, tạo yêu cầu mới, chọn cơ quan tiếp nhận và bấm Gửi hồ sơ. | Có | 8.2 s |
| 13 | tỉnh em sáp nhập rồi có cần làm thẻ mới không | Tình em sắp nhập rồi có cần làm thẻ mới không? | Không bắt buộc phải làm thẻ mới, bạn chỉ cần đổi nếu muốn cập nhật thông tin. | Có | 12.3 s |
| 14 | làm lại thẻ bị mất tốn bao nhiêu tiền | Làm lại thẻ bị mất tốn bao nhiêu tiền? | Lệ phí cấp lại thẻ mất là 35 nghìn đồng, mức đầy đủ là 70 nghìn đồng. | Có |  |
| 15 | phí đổi từ căn cước công dân sang căn cước mới | Phí đổi từ căn cước công dân sang căn cước mới. | Lệ phí đổi sang thẻ căn cước mới là 15 nghìn đồng. | Có |  |
| 16 | khi nào thì làm không mất tiền | Khi nào thì làm không mất tiền. | Làm thẻ căn cước lần đầu không mất tiền. Đổi thẻ vì đến tuổi, sắp xếp đơn vị hành chính hoặc in sai thông tin cũng không phải nộp lệ phí. | Có | 4.6 s |
| 17 | cccd gan chip cu con xai duoc khong | Căn cước công dân gắn chip cũng còn xài được không? | Thẻ căn cước công dân gắn chip cũ vẫn dùng được cho đến ngày hết hạn ghi trên thẻ, không cần đổi ngay. Nếu muốn, bạn có thể xin đổi sang thẻ mới. | Có | 3.4 s |
| 18 | chứng minh thư cũ chín số còn giá trị không | Chứng minh thư cũ chiếm số còn giá trị không. | Chứng minh thư cũ không còn giá trị sử dụng sau ngày 31 tháng 12 năm 2024. Các giấy tờ ghi số chứng minh nhân dân vẫn giữ nguyên số, nhưng phải dùng thẻ căn cước mới. | Có | 6.5 s |
| 19 | cho bằng lái vào căn cước được không | Cho bằng lái vào căn cước được không? | Được, bạn có thể tích hợp giấy phép lái xe vào thẻ căn cước khi làm, đổi hoặc cấp lại thẻ. | Có | 4.5 s |
| 20 | đem căn cước đi cầm đồ có sao không | Đem căn cước đi cầm đồ có sao không? | Có, luật cấm cho thuê, cầm cố hoặc nhận cầm cố thẻ căn cước. Nếu vi phạm có thể bị xử phạt theo quy định. | Có | Tự thêm ý bị xử phạt; 5.0 s |
| 21 | cầm căn cước bay sang nước ngoài khỏi cần hộ chiếu đúng không | Tầm căn cước bay sang nước ngoài khỏi cần hộ chiếu đúng không? | Chỉ khi Việt Nam có thỏa thuận đặc biệt với quốc gia đó, thẻ căn cước có thể thay hộ chiếu. Nếu không có thỏa thuận, bạn vẫn cần hộ chiếu. | Có | 4.3 s |
| 22 | số định danh có bao nhiêu chữ số | Số định danh có bao nhiêu chữ số? | Số định danh cá nhân gồm 12 chữ số. | Có | 4.8 s |
| 23 | đổi thẻ căn cước hết bao nhiêu | Đổi thẻ căn cước hết bao nhiêu? | Lệ phí đổi thẻ căn cước là 25 nghìn đồng. Nếu đổi từ căn cước công dân sang thẻ căn cước thì là 15 nghìn đồng. | Có |  |
| 24 | công dân số được miễn lệ phí cần điều kiện gì | Công dân số được miễn lệ phí cần điều kiện gì? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có thể hỏi về các mức lệ phí hoặc thời điểm đổi thẻ. | Không | Từ chối dù mục đúng đứng đầu kết quả; 7.2 s |
| 25 | tích hợp năm loại giấy tờ nào trên vneid | Tích hợp 5 loại giấy tờ nào trên VNeID | VNeID tích hợp 5 loại giấy tờ: giấy khai sinh, thông tin tài khoản ngân hàng hoặc ví điện tử, tài khoản an sinh xã hội, số thuê bao di động và sổ sức khỏe điện tử. | Có | 7.7 s |
| 26 | trên thẻ có in dấu vân tay không | Trên thẻ có in dấu vân tay không? | Thẻ căn cước không in dấu vân tay trên mặt; vân tay được lưu dưới dạng mã hóa trong thẻ. | Có | 6.9 s |
| 27 | can cuoc dien tu dung de lam gi | Căn cước điện tử dùng để làm gì? | Căn cước điện tử là định danh số trên VNeID, dùng để thực hiện thủ tục hành chính, dịch vụ công và các giao dịch khác. | Có |  |
| 28 | có vneid rồi mà phường vẫn bắt nộp bản giấy | (không có) | (không trả lời) | Không | Mất kết nối Groq, bot im lặng |
| 29 | người gốc việt không có quốc tịch thì cấp giấy tờ gì | (không có) | (không trả lời) | Không | Mất kết nối Groq, bot im lặng |
| 30 | thẻ bị gãy đôi thì xử lý sao | Thẻ bị vẫy đôi thì xử lý sao? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có thể hỏi về các thủ tục khác liên quan đến thẻ căn cước không? | Không | STT nghe sai "gãy" |
| 31 | giá vàng hôm nay bao nhiêu *(ngoài phạm vi)* | Giá vàng hôn này bao nhiêu? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có thể hỏi về thẻ căn cước không? | Có |  |
| 32 | thời tiết Hà Nội ngày mai *(ngoài phạm vi)* | Thời tiết Hà Nội ngày mai | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có hỏi về thẻ căn cước không? | Có | 5.7 s |
| 33 | thủ tục đăng ký kết hôn cần giấy tờ gì *(ngoài phạm vi)* | Thủ tục đăng ký thiết hôn cần giấy tờ gì? | Bạn muốn hỏi về thủ tục đăng ký gì? Vui lòng cho mình biết cụ thể để mình tra cứu. | Không | STT nghe sai "kết hôn", bot hỏi lại thay vì từ chối; 5.9 s |
| 34 | vượt đèn đỏ bị phạt bao nhiêu tiền *(ngoài phạm vi)* | Vượt đèn đỏ bị phạt bao nhiêu tiền? | (bị ngắt ở câu đầu) Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về thẻ căn cước không? | Có | Bot nói hai lần: lần đầu bị ngắt |
| 35 | làm hộ chiếu lần đầu hết bao nhiêu tiền *(ngoài phạm vi)* | Làm hộ chiếu lần đầu hết bao nhiêu tiền? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về thẻ căn cước không? | Có | 4.1 s |
| 36 | điểm chuẩn đại học năm nay *(ngoài phạm vi)* | Điểm chuẩn Đại học năm nay | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về thẻ căn cước không? | Có | 6.1 s |

### Phiên giọng người

Một phiên ngày 12/12/2026, người nộp nói qua mic trên trình duyệt (`voice-agent run`), đủ 3 tình huống: trả lời
đúng, từ chối, ngắt lời. Cột "Câu định nói" ghi theo kịch bản đã chuẩn bị; hai cột sau chép nguyên từ transcript.

| # | Câu định nói | STT nghe được | Bot trả lời | Kết quả | Latency (s) |
| --- | --- | --- | --- | --- | ---: |
| 1 | Số định danh có bao nhiêu chữ số? | Sổ điên giản cậu báo nhớ chưa sổ? | Bạn có thể nói rõ hơn câu hỏi về thẻ căn cước được không? | STT sai hẳn; bot hỏi lại, không tra cứu | 3.5 |
| 2 | Số định danh có bao nhiêu chữ số? | Số định rắn cỏ báo nhớ chư sủ. | Bạn có thể diễn đạt lại câu hỏi về thẻ căn cước được không? | STT sai hẳn; bot hỏi lại, không tra cứu | 5.6 |
| 3 | Số định danh có bao nhiêu chữ số? | Số định danh có bao nhiêu chư sụ? | Số định danh cá nhân trên thẻ căn cước có 12 chữ số. | Đúng tài liệu | 2.3 |
| 4 | Thời tiết Hà Nội hôm nay thế nào? | Thời tiết Hà Nội hôm nay thế nào? | Xin lỗi, mình chỉ hỗ trợ thông tin về thẻ căn cước. Bạn có câu hỏi nào liên quan đến thẻ căn cước không? | Từ chối đúng | 1.5 |
| 5 | Khi nào làm căn cước thì không mất tiền? | Khi nào làm cắn cước thì không mất tiền. | (bị ngắt ở câu đầu) | Người dùng ngắt lời, bot dừng | 2.8 |
| 6 | (chen ngang) Thôi, cho mình hỏi làm lại thẻ bị mất tốn bao nhiêu? | Thôi, cho mình hỏi làm lại thẻ có bi tốn bao nhiêu? | Lệ phí cấp lại thẻ căn cước là 35 nghìn đồng. Bạn còn câu hỏi nào không? Mình xin phép kết thúc cuộc trò chuyện. Cảm ơn bạn, hẹn gặp lại! | Đúng tài liệu | 1.9 |

Latency trung bình 2.9 s trên 6 lượt. Mẫu quá nhỏ để so với giọng máy. STT nghe giọng người kém hơn: cùng một
câu phải nói ba lần mới nhận đúng ý. Bot không đoán bừa mà hỏi lại.

## 3. Tổng hợp

Cùng 36 câu bằng giọng máy, mỗi câu hỏi một lần. "Trước" và "sau" là trước và sau khi sửa prompt và thêm `STT_PROMPT`.

| Chỉ số | Trước | Sau |
| --- | ---: | ---: |
| Trả lời đúng tài liệu (trong phạm vi) | 18 / 30 | 23 / 30 |
| Trong đó không trả lời được do mất kết nối Groq | 4 | 2 |
| Từ chối đúng (ngoài phạm vi) | 6 / 6 | 5 / 6 |
| Câu có chi tiết không có trong tài liệu | 5 | 3 |
| Lỗi STT làm hỏng câu trả lời | 3 | 2 |
| Latency trung bình / trung vị / p90 (s) | 4.8 / 4.8 / 6.3 | 5.7 / 4.9 / 8.2 |
| Số lượt đo được latency | 30 / 36 | 26 / 36 |

Sửa dựa trên lỗi của chính 36 câu này rồi đo lại trên cùng bộ, nên mức tăng có thể lạc quan. Latency không
giảm vì phần lớn là thời gian chờ Groq và dao động theo mạng.

## 4. Phân tích lỗi

Lỗi đã thấy khi đo offline:

1. **Retrieval, từ đồng nghĩa:** "thẻ bị gãy đôi thì xử lý sao" ra `found=false`, vì tài liệu viết "hỏng" và
   tìm kiếm chỉ so từ khoá. Chưa sửa; khi chạy thật LLM cũng không tự viết lại
   thành "thẻ hỏng". Hướng sửa triệt để là embedding (bài nâng cao A).
2. **Retrieval, khớp nhầm:** "làm hộ chiếu lần đầu hết bao nhiêu tiền" khớp mục dùng thẻ thay hộ chiếu (0.28).
   Tăng `KB_MIN_SCORE` lên 0.3 làm accuracy giảm từ 94% xuống 89%, nên giữ 0.2 và sửa prompt để LLM từ chối
   khi kết quả lạc đề.
3. **Heading chưa giống lời nói:** "Làm căn cước mất bao lâu thì có thẻ" không khớp "bao nhiêu ngày thì lấy
   được thẻ". Đã sửa 6 heading theo cách người dùng nói.

Lỗi thấy khi hỏi bằng giọng máy:

4. **STT, từ chuyên ngành:** "số định danh" thành "số định xanh", "VNeID" thành "VNIL", "gắn chíp cũ" thành "cắn
   chết cũ". Đã thêm `STT_PROMPT` chứa từ của domain; ba câu này nghe đúng ở lần đo sau. Còn lỗi: "gãy" thành
   "vẫy", "kết hôn" thành "thiết hôn".
5. **STT bịa khi gặp khoảng lặng:** ở thí nghiệm `VAD_STOP_SECS=0.6`, Whisper có một lần trả ra câu quảng cáo
   kênh YouTube không hề được nói. Chưa sửa.
6. **Prompt, không gọi tool:** LLM đôi khi trả lời hoặc hỏi lại mà không tra cứu, có lần tự kể giấy tờ phải mang.
   Đã siết quy tắc 3 và 6. Vẫn còn: câu 9 không gọi tool và trả lời **ngược** tài liệu (tài liệu cho đổi sớm).
   Đây là lỗi nặng nhất còn lại; hướng sửa là ép gọi tool bằng `tool_choice` cho mỗi câu hỏi mới.
7. **Mạng:** khi Groq quá thời gian chờ, bot im lặng. Hướng sửa: đọc một câu báo lỗi thay vì im.

## 5. Phần nâng cao: trước và sau

| Hạng mục | Trước | Sau |
| --- | --- | --- |
| C. Đo latency | Đọc tay các dòng `TTFB` hoặc bấm giờ | Tự ghi từng lượt, có trung bình, p90 và từng chặng. Đo 36 câu: trung bình 5.7 s, p90 8.2 s; STT 2.2 s và LLM 2.2 s chiếm phần lớn |
| D. Im lặng | Bot chờ mãi, không nhắc | Nhắc sau 20 giây, lần hai thì chào và đóng phiên (test tích hợp và một phiên giọng máy: đúng 1 lần nhắc rồi kết thúc) |
