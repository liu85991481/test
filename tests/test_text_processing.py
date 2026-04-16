from adhd_reader.text_processing import split_chinese_sentences, to_chunks


def test_split_chinese_sentences_basic():
    text = "今天状态一般。先读一小段！然后继续？最后收尾。"
    assert split_chinese_sentences(text) == [
        "今天状态一般。",
        "先读一小段！",
        "然后继续？",
        "最后收尾。",
    ]


def test_to_chunks_two_sentences_per_chunk():
    sentences = ["a。", "b。", "c。", "d。", "e。"]
    assert to_chunks(sentences, chunk_size=2) == [
        ["a。", "b。"],
        ["c。", "d。"],
        ["e。"],
    ]
