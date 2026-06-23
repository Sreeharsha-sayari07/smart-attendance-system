import face_recognition, os, pickle
from pathlib import Path

data_dir = 'data'
all_encodings = []
all_names = []

for person_name in os.listdir(data_dir):
    person_path = os.path.join(data_dir, person_name)
    image_files = list(Path(person_path).glob('*.jpg'))
    print(f'Processing {person_name}: {len(image_files)} photos...')
    success = 0
    for img_path in image_files:
        img = face_recognition.load_image_file(str(img_path))
        encs = face_recognition.face_encodings(img)
        if encs:
            all_encodings.append(encs[0])
            all_names.append(person_name)
            success += 1
    print(f'  Encoded {success}/{len(image_files)}')

os.makedirs('encodings', exist_ok=True)
with open('encodings/encodings.pkl', 'wb') as f:
    pickle.dump({'encodings': all_encodings, 'names': all_names}, f)

print(f'Done! Saved {len(all_encodings)} encodings for {len(set(all_names))} people.')