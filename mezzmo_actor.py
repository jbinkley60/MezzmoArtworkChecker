# -*- coding: utf-8 -*-
# #!/usr/bin/python
import os, fnmatch, sys, csv
from datetime import datetime, timedelta
import actor_imdb, actor_tmdb, time
from movie_tmdb import nfoMenu
from common import initializeLog, genLog, openActorDB, checkDatabase, updateMezzmoFile
from mezzmo_maint import mezzmomaintmenu

mezzmodbfile = ''
mezzmoposterpath = ''
lastime = ''
csvout = ''
imageout = ''
badimage = ''
imdb_key = ''
imdb_count = '20'
imdb_limit = '1000'
tmdb_key = ''
tmdb_count = '20'
tmdb_limit = '1000'
tmdbact = imdbact = 0
tmdbtry = imdbtry = 0
tmdbskip = 0
imdbskip = 0
imdbusy = 0
retry_limit = 5
imgsize = 'w300'
actordb = 'mezzmo_artwork.db'
sysarg1 = ''
sysarg2 = ''
ac_config = {}
if len(sys.argv) == 2:
    sysarg1 = sys.argv[1].lower()
if len(sys.argv) == 3:
    sysarg1 = sys.argv[1].lower()    
    sysarg2 = sys.argv[2].lower()

version_name = 'version v1.0.26'
version  = "1.0.26"

def getConfig():

    try:
        global mezzmodbfile, mezzmoposterpath, imdb_key, imdb_count, imdb_limit
        global tmdb_key, tmdb_count, tmdb_limit, retry_limit, actordb, imgsize
        global ac_config
        print ("Mezzmo actor comparison " + version_name)        
        fileh = open("config.txt")                                     # open the config file
        linecount = len(fileh.readlines())
        fileh.seek(0)                                                  # Move file pointer to the beginning 
        data = fileh.readline()
        dataa = data.split('#')                                        # Remove comments
        data = dataa[0].strip().rstrip("\n")                           # cleanup unwanted characters
        mezzmodbfile = data + "Mezzmo.db"
        mezzmopath = data
        data = fileh.readline()
        datab = data.split('#')                                        # Remove comments
        mezzmoposterpath = datab[0].strip().rstrip("\n")               # cleanup unwanted characters
        data = fileh.readline()                                        # Get IMDB API key
        if data != '':
            datac = data.split('#')                                    # Remove comments
            imdb_key = datac[0].strip().rstrip("\n")                   # cleanup unwanted characters
            if 'none' in imdb_key.lower() or 'your' in imdb_key.lower() or len(imdb_key) == 0:
                imdb_key = 'none' 
        data = fileh.readline()                                        # Get IMDB query count
        if data != '':
            datad = data.split('#')                                    # Remove comments
            count = datad[0].strip().rstrip("\n")                      # cleanup unwanted characters
        if int(count) > int(imdb_limit) or int(imdb_count) > int(imdb_limit):       # Set IMDB limit              
            imdb_count = int(imdb_limit)
        elif sysarg2 == '': 
            imdb_count = count
        data = fileh.readline()                                        # Get TMDB API key
        if data != '':
            datad = data.split('#')                                    # Remove comments
            tmdb_key = datad[0].strip().rstrip("\n")                   # cleanup unwanted characters
        data = fileh.readline()                                        # Get TMDB query count
        if data != '':
            datae = data.split('#')                                    # Remove comments
            count = datae[0].strip().rstrip("\n")                      # cleanup unwanted characters
        if int(count) > int(tmdb_limit) or int(tmdb_count) > int(tmdb_limit):       # Set TMDB limit              
            tmdb_count = int(tmdb_limit)
            print('TMDB query count exceeded maximum.  Reset to ' + str(tmdb_limit))
        elif sysarg2 == '':
            tmdb_count = count
        data = fileh.readline()                                        # Get IMDB retry count
        if data != '':
            datad = data.split('#')                                    # Remove comments
            datae = int(datad[0].strip().rstrip("\n"))                 # cleanup unwanted characters
            if datae < 11: 
                retry_limit = datae                                    # update IMDB retry count
        #print ('Retry count is: ' + str(retry_limit))
        data = fileh.readline()                                        # Logfile location
        if data != '':
            datai = data.split('#')                                    # Remove comments
            logoutfile = datai[0].strip().rstrip("\n")                 # cleanup unwanted characters         
        else:
            logoutfile = 'logfile.txt'                                 # Default to logfile.txt            
        if linecount >= 9:
            data = fileh.readline()                                    # Check for actor image size option
            if data != '':
                dataj = data.split('#')                                # Remove comments
                imginit = dataj[0].strip().rstrip("\n").lower()        # cleanup unwanted characters
                if imginit in ['w300', 'w500', 'w780']:                # check for valid setting
                    imgsize = imginit
        if linecount >= 10:
            data = fileh.readline()                                    # Check Mezzmo DB connection mode option
            if data != '':
                datak = data.split('#')                                # Remove comments
                mezzinit = datak[0].strip().rstrip("\n").lower()       # cleanup unwanted characters
                if mezzinit in ['1', '2']:                             # check for valid setting
                    mezzconn = mezzinit
                else:
                    mezzconn = '1'                                     # Default to journal mode
        else:
            mezzconn = '1'                                             # handle line missing from config file
        if linecount >= 11:
            data = fileh.readline()                                    # select Mezzmo full / simple queries for TV Show search
            if data != '':
                datal = data.split('#')                                # Remove comments
                mezzinit = datal[0].strip().rstrip("\n").lower()       # cleanup unwanted characters
                if mezzinit in ['yes', 'no']:                          # check for valid setting
                    mezzfull = mezzinit
                else:
                    mezzfull = 'yes'                                   # Default to full query
        else:
            mezzfull = 'yes'                                           # handle line missing from config file
        if linecount >= 12:
            data = fileh.readline()                                    # Langauge for TMDB queries
            if data != '':
                datam = data.split('#')                                # Remove comments
                lang = datam[0].strip().rstrip("\n").lower()           # cleanup unwanted characters
                if lang in ['en', 'es', 'de', 'fr']:                   # check for valid setting
                    language = lang
                else:
                    language = 'en'                                    # Default to full query
        else:
            language = 'en'                                            # handle line missing from config file
        if linecount >= 13:
            data = fileh.readline()                                    # Userposter output location
            if data != '':
                datan = data.split('#')                                # Remove comments
                uploc = datan[0].strip().rstrip("\n").lower()          # cleanup unwanted characters
                if uploc in ['local', 'server']:                       # check for valid setting
                    uplocation = uploc
                else:
                    uplocation = 'local'                               # Default to full query
        else:
            uplocation = 'local'                                       # handle line missing from config file
        if linecount >= 14:
            data = fileh.readline()                                    # NFO output location
            if data != '':
                datao = data.split('#')                                # Remove comments
                nfolocation = datao[0].strip().rstrip("\n").lower()    # cleanup unwanted characters
        else:
            nfolocation = 'local'                                      # handle line missing from config file
        if linecount >= 15:
            data = fileh.readline()                                    # Number of Mezzmo backups to retain
            if data != '':
                datap = data.split('#')                                # Remove comments
                mezzbackups = datap[0].strip().rstrip("\n").lower()    # cleanup unwanted characters
                try:
                    result = int(mezzbackups)                          # Is value integer ?
                except:
                    mezzbackups = '10'
        else:
            mezzbackups = '10'                                         # handle line missing from config file
        if linecount >= 16:
            data = fileh.readline()                                    # Minimum disk space for Mezzmo backups
            if data != '':
                dataq = data.split('#')                                # Remove comments
                mezzdisksp = dataq[0].strip().rstrip("\n").lower()     # cleanup unwanted characters
                try:
                    result = int(mezzdisksp)                           # Is value integer ?
                except:
                    mezzdisksp = '50'
        else:
            mezzdisksp = '50'                                          # handle line missing from config file
        if linecount >= 17:
            data = fileh.readline()                                    # select fetching guest stars
            if data != '':
                datar = data.split('#')                                # Remove comments
                guestinit = datar[0].strip().rstrip("\n").lower()      # cleanup unwanted characters
                if guestinit in ['yes', 'no']:                         # check for valid setting
                    getguest = guestinit
                else:
                    getguest = 'yes'                                   # Default to get guest stars
        else:
            getguest = 'yes'                                           # handle line missing from config file
        if linecount >= 18:
            data = fileh.readline()                                    # select NFO subfolders
            if data != '':
                datas = data.split('#')                                # Remove comments
                subfinit = datas[0].strip().rstrip("\n").lower()       # cleanup unwanted characters
                if subfinit in ['yes', 'no']:                          # check for valid setting
                    subfold = subfinit
                else:
                    subfold = 'no'                                     # Default to no subfolders
        else:
            subfold = 'no'                                             # handle line missing from config file
        fileh.close()                                                  # close the file


        ac_config = {
                     'dbfile': mezzmodbfile,
                     'mezzmopath': mezzmopath,
                     'mezzmoposterpath': mezzmoposterpath,
                     'imdb_key': imdb_key,
                     'imdb_count': imdb_count,
                     'tmdb_key': tmdb_key,
                     'tmdb_count': tmdb_count,
                     'retry_limit': retry_limit,
                     'logoutfile': logoutfile,
                     'actordb': actordb,
                     'imgsize': imgsize,
                     'mezzconn': mezzconn,
                     'mezzfull': mezzfull,
                     'language': language,
                     'uplocation': uplocation,
                     'nfolocation': nfolocation,
                     'mezzbackups': mezzbackups,
                     'mezzdisksp': mezzdisksp,
                     'getguest': getguest,
                     'subfold': subfold
                    }
        
        initializeLog(ac_config)                 # Initial logger global variables

        if len(mezzmodbfile) < 5 or len(mezzmoposterpath) < 5:
            mgenlog = "Invalid configuration file.  Please check the config.txt file."
            genLog(mgenlog, 'Yes')
            sys.exit()
        else:
            mgenlog = "Mezzo database file location: " + mezzmodbfile
            genLog(mgenlog, 'Yes')
            mgenlog = "Mezzmo artwork folder: " + mezzmoposterpath
            genLog(mgenlog, 'Yes')

        configuration = [mezzmodbfile, mezzmoposterpath, imdb_key, imdb_count, tmdb_key]
        configuration1 = [tmdb_count, retry_limit, logoutfile, imgsize, mezzconn, mezzfull, language,  \
        uplocation, mezzbackups, mezzdisksp, getguest, subfold]
        mgenlog = ("Mezzmo Artwork Checker started - " + version)
        genLog(mgenlog, 'Yes')
        genLog(str(configuration))               # Record configuration to logfile
        genLog(str(configuration1))       
        mgenlog = "Finished reading config file."
        genLog(mgenlog, 'Yes')       
        #print(imdb_key)
        #print('IMDB key length is: ' + str(len(imdb_key)))
        #print(imdb_count)

    except Exception as e:
        print (e)
        genLog('Error getting configuration file.  check logfile' +str(e))
        sys.exit()


def checkClean(sysarg, sysargc):

    global csvout, imageout, badimage, imdb_count, tmdb_count, sysarg2
    global ac_config
    if len(sysarg) > 1 and sysarg not in ['clean', 'csv', 'images', 'bad', 'noactor', 'meta', 'mezzmo']:
        displayHelp()
        sys.exit()
    elif 'clean' in sysarg:
        mgenlog = ' \nCleaning all records from the artwork tracker database.'
        genLog(mgenlog, 'Yes')
        db = openActorDB() 
        db.execute('DELETE FROM actorArtwork',)
        db.execute('DELETE FROM userPosterFile',)
        db.execute('DELETE FROM posterFile',)
        db.commit()
        db.close()
        mgenlog = 'Artwork tracker database successfully cleaned.'
        genLog(mgenlog, 'Yes')
        mgenlog = 'Rerun the artwork tracker to repopulate the database.'
        genLog(mgenlog, 'Yes')
        sys.exit()
    elif 'csv' in sysarg:
        csvout = 'true'
        mgenlog = 'CSV file output selected.'
        genLog(mgenlog, 'Yes') 
    elif 'images' in sysarg:
        imageout = 'true'
        mgenlog = 'TMDB image fetching selected.'
        genLog(mgenlog, 'Yes') 
        try:
            imdb_count = tmdb_count = int(sysargc)
            mgenlog = 'TMDB query count entered: ' + sysargc
            genLog(mgenlog, 'Yes')              
        except:
            if sysargc != '':
                mgenlog = 'The images query count was not a valid number.  Defaulting to config.txt values.'
                genLog(mgenlog, 'Yes')
                sysarg2 = ''      
    elif 'bad' in sysarg:
        badimage = 'true'
        print('Bad image file marking selected.')
    elif 'meta' in sysarg.lower():
        getConfig()
        mgenlog = 'Mezzmo Artwork Checker started with meta command line argument'
        genLog(mgenlog)
        nfoMenu(ac_config, sysarg.lower())
        sys.exit()
    elif 'mezzmo' in sysarg.lower():
        getConfig
        mgenlog = 'Mezzmo Artwork Checker started with mezzmo command line argument'
        genLog(mgenlog)
        mezzmomaintmenu(ac_config)
        sys.exit()

def displayHelp():                                 #  Command line help menu display

        os.system('cls')
        print('=========================================================================================')
        print('The only valid commands are -  clean, csv, images, bad, meta and mezzmo  \nExample:  mezzmo_actor.py images')
        print('\n         -\tProviding no arguments runs the artwork tracker normally.')
        print('\nclean    -\tWill remove entries from all tables in artwork tracker database.')
        print('\ncsv      -\tWill run the actor comparison and provide a csv file for the actorArtwork')
        print('\t\ttable and an actor no match csv file which are Mezzmo actors without')
        print('\t\ta Poster or UserPoster file.')
        print('\nnoactor  -\tCreates a CSV file with Mezzmo information for actors not found in TMDB or IMDB')
        print('\nnoactor all -\tCreates a CSV file with Mezzmo information for actors not found in TMDB or IMDB')
        print('\t\tand creates CSV file of all movies with matching actors.')  
        print('\nimages   -\tWill fetch missing actor images. TMDB will ge attempted first and if a valid ')
        print('\t\tIMDB API Key is found in the config file, IMDB will then be checked.')
        print('\t\tYou can also enter an optional query count value with images.')
        print('\n\t\tExample:   mezzmo_actor.py images 100     (Perform 100 TMDB image queries) ') 
        print('\nbad      - \tFollowed by the image file name will mark an actor as having a bad image')
        print('\t\tand image checking on TMDB and IMDB will be skipped for this actor.')
        print('\n\t\tExample:   mezzmo_actor.py bad john-doe   (File extension is optional)  ')
        print('\nmeta	  -     Metadata menu to create NFO files or directly Mezzmo for movies and episodes')
        print('\nmezzmo   -	Mezzmo Database Maintenance Utilities like Backups, Compacting, Reindexing etc..')
        print('=========================================================================================')
  

def getMezzmo(dbfile):                  #  Query and import / update Mezzmo actors
    
    try:
        from sqlite3 import dbapi2 as sqlite
    except:
        from pysqlite2 import dbapi2 as sqlite

    try:
        mgenlog = 'Getting Mezzmo database actor records.'
        genLog(mgenlog, 'Yes')                           
        db = sqlite.connect(dbfile)

        dbcurr = db.execute('SELECT Data, ID FROM MGOFileArtist',)
        dbtuples = dbcurr.fetchall()
        del dbcurr
        db.close()

        actdb = openActorDB()
        actdb.execute('UPDATE actorArtwork SET mezzmoChecked = NULL',)    #  Clear Mezzmo match         
        actdb.commit()
        for a in range(len(dbtuples)):
            #print (dbtuples[a][0])
            pactormodify = dbtuples[a][0].lower().replace(' ', '-').replace('.','-').replace('&','-').replace("'",'-')
            actormodify = pactormodify.replace("(",'-').replace(')','-').replace('"','-').replace(',','')
            currDateTime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            curp = actdb.execute('SELECT actor FROM actorArtwork WHERE actor=?',(dbtuples[a][0],))  #  Check actorArtwork
            actortuple = curp.fetchone()
            if not actortuple and len(dbtuples[a][0]) > 0: 
                actdb.execute('INSERT into actorArtwork (dateAdded, actor, actorID, actorMatch, mezzmoChecked)   \
                values (?, ?, ?, ?, ?)', (currDateTime, dbtuples[a][0], dbtuples[a][1], actormodify, 'Yes',))
            else:
                actdb.execute('UPDATE actorArtwork SET mezzmoChecked=?, actorID=? WHERE actor=?',                 \
                ('Yes', dbtuples[a][1], dbtuples[a][0],))
        actdb.execute('UPDATE actorArtwork SET mezzmoChecked=? WHERE mezzmoChecked IS NOT ?', ('Deleted','Yes',))
             
        actdb.commit()
        curp = actdb.execute('SELECT count (*) FROM actorArtwork WHERE mezzmoChecked IS NOT ?', ('Deleted',))
        counttuple = curp.fetchone()
        mgenlog = 'Mezzo actor records found: ' + str(counttuple[0])
        genLog(mgenlog, 'Yes')  
        del curp
        actdb.close()

    except Exception as e:
        print (e)
        mgenlog = 'There was an error getting Mezzmo actor records.'
        genLog(mgenlog, 'Yes')  
        pass


def getMezzmoFile(dbfile, sysarg, sysarg2):          #  Query and export actors not found on TMDB / IMDB
    
    try:
        from sqlite3 import dbapi2 as sqlite
    except:
        from pysqlite2 import dbapi2 as sqlite

    try:
        if sysarg == 'noactor':
            mgenlog = 'Getting Mezzmo database actor index records.'
            genLog(mgenlog, 'Yes')                           
            actdb = openActorDB()
            actdb.execute('DELETE FROM actorIndex',)
            actdb.execute('DELETE FROM mezzmoFile',)
            actdb.execute('DELETE from mezzmoMovies',)
            actdb.commit()           
            db = sqlite.connect(dbfile)
            dbcurr = db.execute('SELECT FileID, ID FROM MGOFileArtistRelationship',)
            dbtuples = dbcurr.fetchall()
            del dbcurr
            for a in range(len(dbtuples)):
                actdb.execute('INSERT into actorIndex (FileID, ID) values (?, ?)', (dbtuples[a][0], dbtuples[a][1],))
            actdb.commit()
            print ("Finished getting Mezzmo actor index records.") 
            actdb.close()
            db.close()
            updateMezzmoFile()                                       # Update mezzmoFile table from Mezzmo

            if sys.version_info[0] < 3:
                mgenlog = 'The CSV export utility requires Python version 3 or higher'
                genLog(mgenlog, 'Yes') 
                sys.exit()    
            mgenlog = 'CSV noactor file export beginning.'
            genLog(mgenlog, 'Yes') 
            actdb = openActorDB()
            curm = actdb.execute('SELECT actor, checkStatus, Title, file from mezzmoFile   \
            INNER JOIN actorIndex ON mezzmoFile.ID=actorIndex.fileId                       \
            INNER JOIN actorArtwork ON actorIndex.ID=actorArtwork.actorID                  \
            WHERE actorArtwork.checkStatus LIKE ? and mezzmoChecked IS NOT ?               \
            ORDER BY actor ASC', ("No actor%", "Deleted",)) 
            recs = curm.fetchall()
            headers = ['Actor','Status','Title','File Name']
            fpart = datetime.now().strftime('%H%M%S')
            filename = 'no_tmdb_match_' + fpart + '.csv'
            writeCSV(filename, headers, recs)
            del curm            
            actdb.close()
            mgenlog = 'CSV noactor file export completed.'
            genLog(mgenlog, 'Yes') 
            if sysarg2 == 'all':
                mgenlog = 'CSV noactor all file export beginning.'
                genLog(mgenlog, 'Yes') 
                actdb = openActorDB()
                actdb.execute('INSERT into mezzmoMovies (actor, actorID, posterfile,            \
                userPosterFile, title, fileID, file) select actor, actorID,                     \
                actorArtwork.posterFile, actorArtwork.userPosterFile, title, mezzmoFile.ID,     \
                file from mezzmoFile inner join actorIndex ON mezzmoFile.ID = actorIndex.fileID \
                inner join actorArtwork ON actorIndex.ID = actorArtwork.actorID                 \
                where actor is not " " ORDER BY actor, title ASC',)
                actdb.commit() 
                curm = actdb.execute('SELECT * from mezzmoMovies')
                mrecs = curm.fetchall()
                headers = ['Actor','ActorID','PosterFile','User Poster','Title','fileID', 'File Name']
                fpart = datetime.now().strftime('%H%M%S')
                filename = 'all_actor_matches_' + fpart + '.csv'
                writeCSV(filename, headers, mrecs) 
                del curm            
                actdb.close()
                mgenlog = 'CSV noactor all file export completed.'
                genLog(mgenlog, 'Yes') 
            sys.exit()
 
    except Exception as e:
        print (e)
        pass


def getUserPosters(path):

    try:
        mgenlog = "Getting Mezzmo UserPoster files."
        genLog(mgenlog, 'Yes')   
        actdb = openActorDB()
        userposter = path + "UserPoster\\"   
        #print (userposter) 
        listOfFiles = os.listdir(userposter)
        pattern = "*.jpg"
        actdb.execute('DELETE FROM userPosterFile WHERE mezzmoMatch=?', ('No',))
        actdb.commit() 
        for x in listOfFiles:                    
            if fnmatch.fnmatch(x, pattern):
                curp = actdb.execute('SELECT file FROM userPosterFile WHERE file=?',(x,))
                actortuple = curp.fetchone()
                currDateTime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                if not actortuple:
                    currDateTime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    actdb.execute('INSERT into userPosterFile (dateAdded, file) values (?, ?)', \
                    (currDateTime, x,))   
                    curm = actdb.execute('SELECT actor FROM actorArtwork WHERE actorMatch=?',(x[:-4].lower(),))
                    acttuple = curm.fetchone()
                    if acttuple:
                        actdb.execute('UPDATE actorArtwork SET dateAdded=?, userPosterFile=?,   \
                        lastChecked=?, checkStatus=? WHERE actorMatch=?', (currDateTime, x,     \
                        currDateTime, 'Found on Mezzmo', x[:-4].lower()))
                        actdb.execute('UPDATE userPosterFile SET mezzmoMatch=? WHERE file=?',   \
                        ('Yes', x,))
                    else:
                        actdb.execute('UPDATE userPosterFile SET mezzmoMatch=? WHERE file=?',   \
                        ('No', x,)) 
                else:
                    actdb.execute('UPDATE actorArtwork SET userPosterFile=?, lastChecked=?,     \
                    checkStatus=? WHERE actorMatch=?', (x, currDateTime,'Found on Mezzmo',      \
                    x[:-4].lower()))
                    curm = actdb.execute('SELECT actor FROM actorArtwork WHERE actorMatch=?',(x[:-4].lower(),))
                    acttuple = curm.fetchone()
                    if acttuple:              
                        actdb.execute('UPDATE userPosterFile SET mezzmoMatch=? WHERE file=?',   \
                        ('Yes', x,))
                    else:
                        actdb.execute('UPDATE userPosterFile SET mezzmoMatch=? WHERE file=?',   \
                        ('No', x,))
  
        actdb.commit()
        del actortuple, curp, curm, acttuple
        actdb.close()

    except Exception as e:
        print (e)
        pass


def getPosters(path):

    try:
        mgenlog = "Getting Mezzmo Poster files."
        genLog(mgenlog, 'Yes')  
        actdb = openActorDB()
        userposter = path + "Poster\\"   
        #print (userposter) 
        listOfFiles = os.listdir(userposter)
        pattern = "cva_srch*.jpg"
        count = 0
        for x in listOfFiles:                    
            if fnmatch.fnmatch(x, pattern):
                curp = actdb.execute('SELECT file FROM posterFile WHERE file=?',(x,))
                actortuple = curp.fetchone()
                currDateTime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                actquery = x[9:-4].lower()              #  Remove cva-srch- and file extension
                if not actortuple:
                    actdb.execute('INSERT into posterFile (dateAdded, file) values (?, ?)',      \
                    (currDateTime, x,))
                    #print (x)
                    #print (actquery)
                    curm = actdb.execute('SELECT actor FROM actorArtwork WHERE actorMatch=?',(actquery,))
                    acttuple = curm.fetchone()
                    if acttuple:
                        actdb.execute('UPDATE actorArtwork SET dateAdded=?, posterFile=?,       \
                        lastChecked=?, checkStatus=? WHERE actorMatch=?', (currDateTime, x,     \
                        currDateTime, 'Found on Mezzmo', actquery))
                        actdb.execute('UPDATE posterFile SET mezzmoMatch=? WHERE file=?',       \
                        ('Yes', x,))
                    else:
                        actdb.execute('UPDATE posterFile SET mezzmoMatch=? WHERE file=?',       \
                        ('No', x,))
                else:
                    actdb.execute('UPDATE actorArtwork SET posterFile=?, lastChecked=?,         \
                    checkStatus=? WHERE actorMatch=?', (x, currDateTime,'Found on Mezzmo', actquery))  
                    curm = actdb.execute('SELECT actor FROM actorArtwork WHERE actorMatch=?',(actquery,))
                    acttuple = curm.fetchone()
                    if acttuple:
                        actdb.execute('UPDATE posterFile SET mezzmoMatch=? WHERE file=?',       \
                        ('Yes', x,))
                    else:
                        actdb.execute('UPDATE posterFile SET mezzmoMatch=? WHERE file=?',       \
                        ('No', x,))

            count += 1
            if count % 10000 == 0:
                mgenlog = str(count) + ' Mezzmo poster files processed.'
                genLog(mgenlog, 'Yes')          
 
        actdb.commit()
        del actortuple, curp, curm, acttuple
        actdb.close()

    except Exception as e:
        print (e)
        pass


def checkCsv(selected):

    try:
        if selected == 'true':
            if sys.version_info[0] < 3:
                mgenlog = 'The CSV export utility requires Python version 3 or higher'
                genLog(mgenlog, 'Yes')
                sys.exit()    
            mgenlog = 'CSV file export beginning.'
            genLog(mgenlog, 'Yes')
            db = openActorDB()
            curm = db.execute('SELECT * FROM actorArtwork')
            recs = curm.fetchall()
            headers = [i[0] for i in curm.description]
            fpart = datetime.now().strftime('%H%M%S')
            filename = 'actorartwork_' + fpart + '.csv'
            writeCSV(filename, headers, recs)
            curm = db.execute('select * from actorArtwork where posterFile IS NULL and \
            userPosterFile IS NULL',)
            recs = curm.fetchall()
            headers = [i[0] for i in curm.description]
            fpart = datetime.now().strftime('%H%M%S')
            filename = 'actor_no_match_' + fpart + '.csv'
            writeCSV(filename, headers, recs)               
            del curm
            db.close()
            mgenlog = 'CSV file exports completed.'
            genLog(mgenlog, 'Yes')

    except Exception as e:
        print (e)
        pass


def writeCSV(filename, headers, recs):

    try:
        csvFile = csv.writer(open(filename, 'w', encoding = 'utf-8'),
                         delimiter=',', lineterminator='\n',
                         quoting=csv.QUOTE_ALL)
        csvFile.writerow(headers)     # Add the headers and data to the CSV file.
        for row in recs:
            recsencode = []
            for item in range(len(row)):
                if isinstance(row[item], int) or isinstance(row[item], float):  # Convert to strings
                    recitem = str(row[item])
                else:
                    recitem = row[item]
                recsencode.append(recitem) 
            csvFile.writerow(recsencode)               

    except Exception as e:
        print (e)
        pass


def getIMDBimages():                                         #  Fetch missing actor images from IMDB

    try:
        global imdb_key, imdb_count, imageout, imdbact, imdbtry, retry_limit, imdbusy, imgsize, imdbskip
        if imageout == 'true' and imdb_key != 'none':
            mgenlog = 'IMDB image fetching beginning.'
            genLog(mgenlog, 'No')
            print('\n' + mgenlog)
            db = openActorDB()
            curp = db.execute('SELECT actor, checkStatus FROM actorArtwork WHERE checkStatus <> ? \
            ORDER BY lastChecked DESC LIMIT ?', ('Bad Image', int(imdb_count),))
            actortuple = curp.fetchall()        
            #print ('Records returned: ' + str(len(actortuple)))
            for a in range(len(actortuple)):
                actorname = actortuple[a][0]
                cstatus = actortuple[a][1]
                #print(actorname)
                busycount = imdbfetch = 0
                while busycount < retry_limit and imdbfetch == 0:
                    imgresult = actor_imdb.getImage(imdb_key, actorname, cstatus, imgsize)
                    currDateTime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')                
                    if imgresult == 'imdb_found':
                        db.execute('UPDATE actorArtwork SET lastChecked=?, checkStatus=? WHERE actor=?',  \
                        (currDateTime,'Found at IMDB', actorname,))
                        imdbact += 1
                        imdbtry += 1
                        imdbfetch = 1
                    elif imgresult == 'imdb_error':
                        db.execute('UPDATE actorArtwork SET lastChecked=?, checkStatus=? WHERE actor=?',  \
                        (currDateTime,'IMDB error', actorname,))
                        #print('Error fetching IMDB image for: ' + actorname)
                        mgenlog = 'Error fetching IMDB image for: ' + actorname
                        genLog(mgenlog, 'Yes')
                        busycount += 1
                        imdbtry += 1
                        imdbusy += 1
                    elif imgresult == 'imdb_busy':
                        busycount += 1
                        #print('IMDB server busy. Retrying image fetch for: ' + actorname)
                        #print('IMDB server busy count: ' + str(busycount))
                        mgenlog = 'IMDB server busy. Retrying image fetch for: ' + actorname
                        genLog(mgenlog, 'Yes')
                        imdbtry += 1
                        imdbusy += 1
                        time.sleep(2)
                    elif imgresult == 'imdb_nopicture':
                        db.execute('UPDATE actorArtwork SET lastChecked=?, checkStatus=? WHERE actor=?',  \
                        (currDateTime,'No artwork at IMDB', actorname,))
                        busycount = 0
                        imdbtry += 1
                        imdbfetch = 1
                    elif imgresult == 'imdb_notfound':
                        db.execute('UPDATE actorArtwork SET lastChecked=?, checkStatus=? WHERE actor=?',  \
                        (currDateTime,'No actor match at IMDB', actorname,))
                        print('IMDB actor not found in database: ' + actorname)
                        busycount = 0
                        imdbtry += 1
                        imdbfetch = 1
                    elif imgresult == 'imdb_bad' or imgresult == 'imdb_mezzmo' or imgresult == 'tmdb_found':
                        db.execute('UPDATE actorArtwork SET lastChecked=? WHERE actor=?', (currDateTime,  \
                        actorname,))
                        if imgresult == 'tmdb_found':
                            imdbskip += 1
                        imdbfetch = 1
                        imdbtry += 1
                    elif imgresult == 'imdb_skip':
                        db.execute('UPDATE actorArtwork SET lastChecked=?, checkStatus=? WHERE actor=?',  \
                        (currDateTime,'Already found in IMDB', actorname,))
                        imdbskip += 1
                        imdbtry += 1
                        imdbfetch = 1
                    elif imgresult == 'imdb_badkey':
                        #print('IMDB image fetching stopping. Invalid API key.')
                        mgenlog = 'IMDB image fetching stopping. Invalid API key.'
                        genLog(mgenlog, 'Yes')
                        break               
                db.commit()
                if busycount == retry_limit and imdbfetch == 0:          # Stop after busy count reached
                    print('\nThe IMDB server appears to be busy or down.  Skipping fetch for ' + actorname + ' .\n')
                    mgenlog = 'The IMDB server appears to be busy or down.  Skipping fetch for ' + actorname + '.'
                    genLog(mgenlog, 'No')           
            db.close()
            mgenlog = 'IMDB image fetching completed.'
            genLog(mgenlog, 'Yes')

    except Exception as e:
        print (e)
        genLog('IMDB fetch exception error: ' + str(e))
        pass


def getTMDBimages():                                         #  Fetch missing actor images from TMDB

    try:
        global tmdb_key, tmdb_count, imageout, tmdbact, tmdbtry, retry_limit, tmdbskip, imgsize
        if imageout == 'true':
            mgenlog = 'TMDB image fetching beginning.'
            genLog(mgenlog, 'No')
            print('\n' + mgenlog)
            db = openActorDB()
            curp = db.execute('SELECT actor, lastchecked, checkStatus FROM actorArtwork WHERE      \
            checkStatus IS NULL OR checkStatus IS NOT ? AND mezzmoChecked IS NOT ? AND             \
            checkStatus != ? ORDER BY lastChecked ASC LIMIT ?', ('Found on Mezzmo', 'Deleted',     \
            'Bad Image', int(tmdb_count),))
            actortuple = curp.fetchall()        
            #print ('Records returned: ' + str(len(actortuple)))
            for a in range(len(actortuple)):
                actorname = actortuple[a][0]
                pchecktime = actortuple[a][1]
                cstatus = actortuple[a][2]
                #print(actorname)
                currDateTime = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
                #checktime = (datetime.now() + timedelta(days=-14)).strftime('%Y-%m-%d %H:%M:%S')
                #if pchecktime != None and checktime > pchecktime:
                #    cstatus = ''
                #print(checktime)
                imgresult = actor_tmdb.getImage(tmdb_key, actorname, cstatus, imgsize)
                #print(imgresult)
                if imgresult == 'tmdb_error':
                    db.execute('UPDATE actorArtwork SET lastChecked=?, checkStatus=? WHERE actor=?',  \
                    (currDateTime,'TMDB error', actorname,))
                    print('Error fetching TMDB image for: ' + actorname)
                    tmdbtry += 1
                elif imgresult == 'tmdb_busy':
                    print('TMDB fetching skipped. Server busy: ' + actorname)
                    tmdbtry += 1
                elif imgresult == 'tmdb_found':
                    db.execute('UPDATE actorArtwork SET lastChecked=?, checkStatus=? WHERE actor=?',  \
                    (currDateTime,'Found at TMDB', actorname,))
                    tmdbact += 1
                    tmdbtry += 1
                elif imgresult == 'tmdb_skip':
                    db.execute('UPDATE actorArtwork SET lastChecked=?, checkStatus=? WHERE actor=?',  \
                    (currDateTime,'Already found in IMDB', actorname,))
                    tmdbskip += 1
                    tmdbtry += 1
                elif imgresult == 'tmdb_nopicture':
                    db.execute('UPDATE actorArtwork SET lastChecked=?, checkStatus=? WHERE actor=?',  \
                    (currDateTime,'No artwork at TMDB', actorname,))
                    tmdbtry += 1
                elif imgresult == 'tmdb_notfound':
                    db.execute('UPDATE actorArtwork SET lastChecked=?, checkStatus=? WHERE actor=?',  \
                    (currDateTime,'No actor match at TMDB', actorname,))
                    print('TMDB actor not found in database: ' + actorname)
                    tmdbtry += 1
                elif imgresult == 'tmdb_bad' or imgresult == 'tmdb_mezzmo' or imgresult == 'tmdb_found':
                    db.execute('UPDATE actorArtwork SET lastChecked=? WHERE actor=?', (currDateTime,  \
                    actorname,))
                elif imgresult == 'tmdb_badkey':
                    mgenlog = 'TMDB image fetching stopping. Invalid API key.'
                    genLog(mgenlog, 'Yes')
                    break               
                db.commit()                                    
            db.close()
            mgenlog = 'TMDB image fetching completed.'
            genLog(mgenlog, 'Yes')

    except Exception as e:
        print (e)
        genLog('TMDB fetch exception error: ' + str(e))
        pass


def checkBad():                                            # Mark bad image file

    try:
        global badimage, sysarg2
        badlist = []
        badfile = sysarg2.lower().split('.')[0]            # Handle file extension and mixed case
        #print(badfile)
        if badimage == 'true':
            #if len(badfile) < 4:
            if badfile:                                    # Append user entry
                badlist.append(badfile)                    # Process badfiles
            badresult = updateBad(badlist)
            if badresult == 'good':
                mgenlog = 'Bad file processing completed.'
                genLog(mgenlog, 'Yes')
            else:
                mgenlog = 'There was a problem completing the Bad file processing.'
                genLog(mgenlog, 'Yes')
            #displayStats()
            sys.exit()

    except Exception as e:
        print (e)
        pass


def updateBad(actorfiles):                                # Mark bad images from "\bad images"

    try:
        badfolder = "bad images\\"   
        listOfFiles = os.listdir(badfolder)
        pattern = "*.jpg"
        for x in listOfFiles:                             #  Get bad folder list                 
            if fnmatch.fnmatch(x, pattern):
                actorfiles.append(x.split('.')[0] )       #  Remove file extension     
        #print(actorfiles)
        if len(actorfiles) == 0:
            mgenlog = 'There are no bad image files or user entries to process.'
            genLog(mgenlog, 'Yes') 
            return('bad')
        else:
            mgenlog = 'Bad file processing beginning.'
            genLog(mgenlog, 'Yes')
            db = openActorDB()
            count = 0
            for a in range(len(actorfiles)):
                matchfile = actorfiles[a]
                curp = db.execute('SELECT actorMatch FROM actorArtwork WHERE actorMatch=?', (matchfile,))
                actortuple = curp.fetchone()
                if actortuple:
                    currDateTime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')                
                    db.execute('UPDATE actorArtwork SET lastChecked=?, checkStatus=? WHERE actorMatch=?',  \
                    (currDateTime,'Bad Image', matchfile,))
                    count += 1    
                    print('Actor image file marked bad: ' + matchfile) 
                else:
                    print('Actor image file not found in database: ' + matchfile)
            mgenlog = 'Bad image files found: ' + str(count)
            genLog(mgenlog, 'Yes')  
        del curp
        db.commit()
        db.close()
        return('good')

    except Exception as e:
        print (e)
        return('bad')
        pass

def getLast():                                      # Find last time checker ran

    try:
        global lastime
        db = openActorDB()
        curs = db.execute('select lastChecked FROM actorArtwork ORDER BY lastChecked \
        DESC LIMIT 1',)
        counttuple = curs.fetchone()
        if counttuple:
            lastime = str(counttuple[0])
        else:
            lastime = 'Never' 
        
        del curs, counttuple
        db.close()

    except Exception as e:
        print (e)
        pass

def checkLogfile():                                   # Checks / trims the size of the logfile

        #global tr_config
        logoutfile = ac_config['logoutfile']
        fileh = open(logoutfile, "r+", encoding = "iso-8859-1" )    #  open log file
        flines = fileh.readlines()
        fcount = len(flines)
        if fcount > 11000:
            fileh.seek(0)
            fileh.truncate()
            fileh.writelines(flines[fcount - 10000:])
        fileh.close()
        mgenlog = 'The number of lines in the logfile is: ' + str(len(flines))
        genLog(mgenlog) 



def displayStats():                                 # Display stats from Mezzmo Tracker DB

    try:
        global lasttime, tmdbact, imdbact, imdb_count, tmdb_count
        global sysarg1, imdbtry, tmdbtry, imdbusy
        badcount = postfound = nopostmatch = upostfound = dactcount = 0
        actcount = mezcount = nomatch = noupostmatch = noart = noact = 0

        db = openActorDB()        
        curs = db.execute('SELECT count (*) FROM userPosterFile',)
        counttuple = curs.fetchone()
        if counttuple:
            upostfound = str(counttuple[0])        
        curs = db.execute('SELECT count (*) FROM userPosterFile WHERE file like ? or file like ? \
        or file like ? or file like ? or file like ? or file like ?', ('%banner.%', '%keyart.%', \
        '%clearart.%', '%landscape.%', '%clearlogo.%', '%discart.%',))
        counttuple = curs.fetchone() 
        if counttuple:
            extrart = counttuple[0]
        else:
            extrart = 0           
        curs = db.execute('SELECT count (*) FROM userPosterFile WHERE mezzmoMatch=? ',('No',))
        counttuple = curs.fetchone()   
        if counttuple:
            noupostmatch = str(counttuple[0] - extrart)
        curs = db.execute('SELECT count (*) FROM posterFile',)
        counttuple = curs.fetchone()
        if counttuple:
            postfound = str(counttuple[0])        
        curs = db.execute('SELECT count (*) FROM posterFile WHERE mezzmoMatch=? ',('No',))
        counttuple = curs.fetchone()   
        if counttuple:
            nopostmatch = str(counttuple[0])   
        curs = db.execute('select count (*) from actorArtwork where checkStatus=?',  \
        ('Bad Image',))
        counttuple = curs.fetchone()        
        if counttuple:
            badcount =  str(counttuple[0])
        curs = db.execute('select count (*) from actorArtwork where mezzmoChecked=?', ('Yes',))
        counttuple = curs.fetchone()        
        if counttuple:
            actcount =  str(counttuple[0])
        curs = db.execute('select count (*) from actorArtwork where mezzmoChecked=?', ('Deleted',))
        counttuple = curs.fetchone()        
        if counttuple:
            dactcount =  str(counttuple[0])
        curs = db.execute('select count (*) from actorArtwork where checkStatus=?',  \
        ('Found on Mezzmo',))
        counttuple = curs.fetchone()        
        if counttuple:
            mezcount =  str(counttuple[0])
        curs = db.execute('select count (*) from actorArtwork where posterFile IS    \
        NULL and userPosterFile IS NULL',)
        counttuple = curs.fetchone()
        if counttuple:
            nomatch =  str(counttuple[0])       
        curs = db.execute('select count (*) from actorArtwork where checkStatus LIKE \
        ?', ('No artwork%',))
        counttuple = curs.fetchone()        
        if counttuple:
            noart =  str(counttuple[0])
        curs = db.execute('select count (*) from actorArtwork where checkStatus LIKE \
        ?', ('No actor%',))
        counttuple = curs.fetchone()        
        if counttuple:
            noact =  str(counttuple[0])
        currDate = datetime.now().strftime('%Y-%m-%d')
        dateMatch = currDate + '%'
        dqcurr = db.execute('SELECT count (*) from actorArtwork WHERE dateAdded LIKE \
        ? and checkStatus = ?', (dateMatch, 'Found on Mezzmo'))
        daytuple = dqcurr.fetchone()

        os.system('cls')
        mgenlog = 'Mezzmo actor comparison completed successfully.'
        genLog(mgenlog, 'Yes')
        if sysarg1 == 'images':
            mgenlog = "Images added today: \t\t\t" + str(daytuple[0])
            genLog(mgenlog)
            print ("\n" + mgenlog)
            mgenlog = "TMDB query count: \t\t\t" + str(tmdb_count)
            genLog(mgenlog, 'Yes')
            mgenlog = "TMDB image queries:\t\t\t" + str(tmdbtry)
            genLog(mgenlog, 'Yes')
            mgenlog = "TMDB images found on this query: \t" + str(tmdbact)
            genLog(mgenlog, 'Yes')
            mgenlog = "TMDB skipped queries:\t\t\t" + str(tmdbskip)
            genLog(mgenlog, 'Yes')
            mgenlog = "IMDB query count: \t\t\t" + str(imdb_count)
            genLog(mgenlog, 'Yes')
            mgenlog = "IMDB image queries:\t\t\t" + str(imdbtry)
            genLog(mgenlog, 'Yes')
            mgenlog = "IMDB images found on this query: \t" + str(imdbact)
            genLog(mgenlog, 'Yes')
            mgenlog = "IMDB skipped queries:\t\t\t" + str(imdbskip)
            genLog(mgenlog, 'Yes')
            #if imdbusy == 0:
                #spercent = str(100 * ((float(imdb_count) - tmdbact) / imdbtry))
            #spercent = str(100 * (1 - (float(imdbusy) / (imdb_count - tmdbact))))
            if imdbtry > 0:
                spercent = str(100 * (1 - (float(imdbusy) / imdbtry)))
                sfind = spercent.find('.')
                fpercent = spercent[:sfind + 3]
            else:
                fpercent = '0.0'
            mgenlog = "IMDB image query success rate: \t\t" + fpercent + "%"
            genLog(mgenlog, 'Yes')
        print ('\n\t ************  Mezzmo Artwork Checker Stats  *************\n')
        print ("Last time checker ran: \t\t\t" + lastime[:19])  
        print ("Mezzmo actors found: \t\t\t" + actcount)
        print ("Mezzmo actors deleted: \t\t\t" + dactcount)
        print ("Mezzmo Poster files found: \t\t" + postfound)
        print ("Mezzmo Poster files without actor: \t" + nopostmatch)
        print ("Kodi UserPoster Additional Artwork: \t" + str(extrart))
        print ("Mezzmo UserPoster files found: \t\t" + upostfound)
        print ("Mezzmo UserPoster files without actor: \t" + noupostmatch)
        print ("Mezzmo actor not found on IMDB/TMDB: \t" + noact)   
        print ("Mezzmo actors with Good Image:  \t" + mezcount)   
        print ("Mezzmo actors with Bad Image:  \t\t" + badcount)
        print ("Mezzmo actors with no Image:   \t\t" + nomatch)
        print ("Mezzmo actors with no Image found:   \t" + noart)  

        del curs, counttuple
        db.close()

    except Exception as e:
        print (e)
        pass


def checkFolders():				    #  check initial folder structures

    try:
        if not os.path.exists('bad images'):        #  Check bad files location
            os.makedirs('bad images')
        if not os.path.exists('imdb'):              #  Check IMDB files location
            os.makedirs('imdb')
        if not os.path.exists('tmdb'):              #  Check TMDB files location
            os.makedirs('tmdb')
        if not os.path.exists('nfo'):               #  Check nfo files location
            os.makedirs('nfo')
        if not os.path.exists('UserPoster'):        #  Check nfo actor images location
            os.makedirs('UserPoster')
        if not os.path.exists('reports'):           #  Check Mezzmo reports location
            os.makedirs('reports')
    except Exception as e:
        print (e)
        sys.exit()


def optimizeDB():                                   # Optimize database 

    db = openActorDB()
    db.execute('REINDEX',)
    db.execute('VACUUM',)
    db.commit()    
    db.close()
    mgenlog = 'Mezzmo artwork tracker database optimization complete.'
    genLog(mgenlog, 'Yes')


#  Main routines
checkFolders()
getConfig()
checkLogfile()
checkClean(sysarg1, sysarg2)                         # Main sysarg parser for functions
checkBad()
getLast()
checkDatabase()
optimizeDB()
getMezzmo(mezzmodbfile)
getMezzmoFile(mezzmodbfile, sysarg1, sysarg2)
getUserPosters(mezzmoposterpath)
getPosters(mezzmoposterpath)
getTMDBimages()
getIMDBimages()
checkCsv(csvout)
displayStats()


