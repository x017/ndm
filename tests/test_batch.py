import pytest

from ndm.models import BatchDownload


def test_batch_queues_unique_urls_and_retains_failures(manager, file_server):
    result = manager.add_batch(urls=f'{file_server.url}\n\nnot-a-url\n{file_server.url}\n{file_server.url}?two', start_paused=True)
    assert len(result['tasks']) == 2
    assert all(task['status'] == 'paused' for task in result['tasks'])
    assert result['duplicates'] == 1
    assert len(result['errors']) == 1
    assert result['errors'][0]['line'] == 3
    assert result['errors'][0]['url'] == 'not-a-url'


def test_batch_limits_are_checked_before_adding(manager):
    for urls in ['\n ', '\n'.join('https://example.org/' + str(i) for i in range(101))]:
        with pytest.raises(ValueError):
            manager.add_batch(urls=urls)
    assert not manager.tasks
    with pytest.raises(ValueError):
        BatchDownload(urls='x' * 60001)
