def make_fake_get_thumb(params):
    def fake_get_thumb(*args, **kwargs):
        params['args'] = args
        params['kwargs'] = kwargs

        return 'fake_thumbnail'

    return fake_get_thumb
