import h5py

with h5py.File('../Model_2_deep_fake_image/best_model.h5', 'r+') as f:
    model_config_str = f.attrs.get('model_config')
    if model_config_str:
        if isinstance(model_config_str, bytes):
            model_config_str = model_config_str.decode('utf-8')
        import re
        new_config_str = model_config_str.replace('"batch_shape"', '"batch_input_shape"')
        # Replace the complex dtype dictionary with a simple float32 string
        new_config_str = re.sub(r'"dtype": \{"module": "keras", "class_name": "DTypePolicy", "config": \{"name": "([^"]+)"\}, "registered_name": null\}', r'"dtype": "\1"', new_config_str)
        f.attrs.modify('model_config', new_config_str.encode('utf-8'))
        print('Globally replaced batch_shape and stripped DTypePolicy!')
