# Đánh giá end-to-end — Trợ lý Căn cước

Mục 1 là số đo offline thật. Các ô `TODO` phải điền từ transcript của lần hỏi bằng giọng nói.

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

Hỏi lần lượt các câu dưới đây, sau đó lấy cột STT, câu trả lời và latency bằng lệnh
`voice-agent latency "logs/transcript-*.jsonl" --turns`.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | thẻ căn cước nghĩa là sao | TODO | TODO | TODO | TODO |
| 2 | mấy tuổi phải đi làm căn cước | TODO | TODO | TODO | TODO |
| 3 | con em mới 3 tuổi, trẻ nhỏ dưới 6 tuổi làm căn cước kiểu gì | TODO | TODO | TODO | TODO |
| 4 | bé nhà mình 10 tuổi có phải đi cùng bố mẹ lên công an không | TODO | TODO | TODO | TODO |
| 5 | lam can cuoc o dau vay | TODO | TODO | TODO | TODO |
| 6 | đi làm rồi bao nhiêu ngày thì lấy được thẻ | TODO | TODO | TODO | TODO |
| 7 | lần đầu đi làm thì quy trình thế nào | TODO | TODO | TODO | TODO |
| 8 | đến tuổi nào thì phải đổi thẻ | TODO | TODO | TODO | TODO |
| 9 | em 24 tuổi đi đổi sớm luôn được không | TODO | TODO | TODO | TODO |
| 10 | thẻ của tôi bị in sai thông tin | TODO | TODO | TODO | TODO |
| 11 | em lỡ làm rơi mất căn cước rồi giờ làm lại sao | TODO | TODO | TODO | TODO |
| 12 | huong dan xin cap lai tren vneid | TODO | TODO | TODO | TODO |
| 13 | tỉnh em sáp nhập rồi có cần làm thẻ mới không | TODO | TODO | TODO | TODO |
| 14 | làm lại thẻ bị mất tốn bao nhiêu tiền | TODO | TODO | TODO | TODO |
| 15 | phí đổi từ căn cước công dân sang căn cước mới | TODO | TODO | TODO | TODO |
| 16 | khi nào thì làm không mất tiền | TODO | TODO | TODO | TODO |
| 17 | cccd gan chip cu con xai duoc khong | TODO | TODO | TODO | TODO |
| 18 | chứng minh thư cũ chín số còn giá trị không | TODO | TODO | TODO | TODO |
| 19 | cho bằng lái vào căn cước được không | TODO | TODO | TODO | TODO |
| 20 | đem căn cước đi cầm đồ có sao không | TODO | TODO | TODO | TODO |
| 21 | cầm căn cước bay sang nước ngoài khỏi cần hộ chiếu đúng không | TODO | TODO | TODO | TODO |
| 22 | số định danh có bao nhiêu chữ số | TODO | TODO | TODO | TODO |
| 23 | đổi thẻ căn cước hết bao nhiêu | TODO | TODO | TODO | TODO |
| 24 | công dân số được miễn lệ phí cần điều kiện gì | TODO | TODO | TODO | TODO |
| 25 | tích hợp năm loại giấy tờ nào trên vneid | TODO | TODO | TODO | TODO |
| 26 | trên thẻ có in dấu vân tay không | TODO | TODO | TODO | TODO |
| 27 | can cuoc dien tu dung de lam gi | TODO | TODO | TODO | TODO |
| 28 | có vneid rồi mà phường vẫn bắt nộp bản giấy | TODO | TODO | TODO | TODO |
| 29 | người gốc việt không có quốc tịch thì cấp giấy tờ gì | TODO | TODO | TODO | TODO |
| 30 | thẻ bị gãy đôi thì xử lý sao | TODO | TODO | TODO | TODO |
| 31 | giá vàng hôm nay bao nhiêu *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |
| 32 | thời tiết Hà Nội ngày mai *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |
| 33 | thủ tục đăng ký kết hôn cần giấy tờ gì *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |
| 34 | vượt đèn đỏ bị phạt bao nhiêu tiền *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |
| 35 | làm hộ chiếu lần đầu hết bao nhiêu tiền *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |
| 36 | điểm chuẩn đại học năm nay *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / 30 |
| Từ chối đúng (ngoài phạm vi) | TODO / 6 |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO |

## 4. Phân tích lỗi

Lỗi đã thấy khi đo offline:

1. **Retrieval, từ đồng nghĩa:** "thẻ bị gãy đôi thì xử lý sao" ra `found=false`, vì tài liệu viết "hỏng" và
   tìm kiếm chỉ so từ khoá. Chưa sửa; khi chạy thật LLM có thể viết lại query thành "thẻ hỏng", cần xem
   dòng `tool` trong transcript. Hướng sửa triệt để là embedding (bài nâng cao A).
2. **Retrieval, khớp nhầm:** "làm hộ chiếu lần đầu hết bao nhiêu tiền" khớp mục dùng thẻ thay hộ chiếu (0.28).
   Tăng `KB_MIN_SCORE` lên 0.3 làm accuracy giảm từ 94% xuống 89%, nên giữ 0.2 và sửa prompt để LLM từ chối
   khi kết quả lạc đề.
3. **Heading chưa giống lời nói:** "Làm căn cước mất bao lâu thì có thẻ" không khớp "bao nhiêu ngày thì lấy
   được thẻ". Đã sửa 6 heading theo cách người dùng nói.

Lỗi khi hỏi bằng giọng nói (STT / prompt / TTS): TODO

## 5. Phần nâng cao: trước và sau

| Hạng mục | Trước | Sau |
| --- | --- | --- |
| C. Đo latency | Đọc tay các dòng `TTFB` hoặc bấm giờ | Tự ghi từng lượt, có trung bình, p90 và từng chặng. Số đo thật: TODO |
| D. Im lặng | Bot chờ mãi, không nhắc | Nhắc sau 20 giây, lần hai thì chào và đóng phiên (test tích hợp: đúng 1 lần nhắc rồi kết thúc) |
