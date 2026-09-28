-- This is the database for FlamerBoard

CREATE TABLE Flamers (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Future user preferences etc can be stored here, by extending this table.
CREATE TABLE Profiles (
    flamer_id INTEGER PRIMARY KEY REFERENCES Flamers(id),
    real_name VARCHAR(100),
    contact_info TEXT,
    about_me TEXT,
    profile_image VARCHAR(255), -- Link to image or local path or db? Now this is an URL.
    is_hidden BOOLEAN DEFAULT FALSE
);

CREATE TABLE Blazes (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    description TEXT,
    hidden BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Fires (
    id SERIAL PRIMARY KEY,
    subject VARCHAR(255) NOT NULL,
    blaze_id INTEGER REFERENCES Blazes(id), 
    hidden BOOLEAN DEFAULT FALSE,
    created_by INTEGER REFERENCES Flamers(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Flames (
    id SERIAL PRIMARY KEY,
    content TEXT NOT NULL,
    fire_id INTEGER REFERENCES Fires(id),
    hidden BOOLEAN DEFAULT FALSE,
    created_by INTEGER REFERENCES Flamers(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_edited BOOLEAN DEFAULT FALSE
);


-- Optional functionality tables, may be implemented later.
-- These tables are also subject to change without notice.
/* 
CREATE TABLE Flame_images (
    id SERIAL PRIMARY KEY,
    flame_id INTEGER REFERENCES Flames(id),
    image_url TEXT NOT NULL
);

-- This is likely to be too complicated, but a nice idea to have many-to-many relation. Need to either simplify to one dircetional or figure out the bidirectional implementation later.
CREATE TABLE Fire_blazes (
    fire_id INTEGER REFERENCES Fires(fire_id),
    blaze_id INTEGER REFERENCES Blazes(blaze_id),
    PRIMARY KEY (fire_id, blaze_id)
);

*/
